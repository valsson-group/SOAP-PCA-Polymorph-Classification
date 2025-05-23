from ase.io import gromacs 
import numpy as np
from dscribe.descriptors import SOAP
import matplotlib.pyplot as plt
import MDAnalysis as mda
import glob as glob
import os
import argparse

# Define a function to parse command-line arguments
def parse_arguments():
    parser = argparse.ArgumentParser(description='Generate and save SOAP vectors.')
    parser.add_argument('--r_cut', type=float, default=7.0,
                        help='Cutoff radius for SOAP descriptor (default is 7.0).')
    parser.add_argument('--n_max', type=int, default=10,
                        help='Maximum number of radial basis functions (default is 10).')
    parser.add_argument('--l_max', type=int, default=6,
                        help='Maximum degree of spherical harmonics (default is 6).')
    parser.add_argument('--heavy_atom_averaging', action='store_true',
                        help='Flag to enable only heavy atom averaging(excluding -H atoms) (default is False).')     
    parser.add_argument('--save_directory', type=str, required=True, help='Directory to save SOAP vectors.')
    parser.add_argument('--frames_directory',type=str,required=True,help='Directory of the frames for the analysis')
    args = parser.parse_args()
    return args


def calculate_average_per_molecule(gro_file, r_cut, n_max=10, l_max=6, heavy_atom_averaging=True):
    heavy_atom_averaging=False
    # Load the .gro file using MDAnalysis
    u = mda.Universe(gro_file)

    # Get the first molecule and its atoms
    atoms_one_molecule = u.residues[0].atoms
    molecule_length = len(atoms_one_molecule)
    print(molecule_length)
    # Get atom types and the number of molecules
    atom_types = np.unique(atoms_one_molecule.types)
    atoms_to_calculate=atom_types
    atoms_to_average=atom_types

    if 'DUMMY' in atoms_to_calculate:
        print("Dummy atoms present")
        atoms_to_calculate=np.delete(atom_types, np.where(atom_types == 'DUMMY'))
        atoms_to_average=atoms_to_calculate

    if heavy_atom_averaging:
        atoms_to_average = np.delete(atom_types, np.where(atom_types == 'H'))

    number_molecules = u.residues.n_residues

    # Load the .gro file using ASE for SOAP calculation
    gro = gromacs.read_gromacs(gro_file)

    if 'DUMMY' in atoms_to_calculate:
        print("Dummy atoms present")
        atoms_to_calculate=np.delete(atom_types, np.where(atom_types == 'DUMMY'))

    number_molecules = u.residues.n_residues

    # Load the .gro file using ASE for SOAP calculation
    gro = gromacs.read_gromacs(gro_file)
    chemical_symbols=np.array(gro.get_chemical_symbols())

    for symbol in chemical_symbols:
        if symbol not in atoms_to_calculate:
            del gro[[atom.index for atom in gro if atom.symbol==symbol]]


    # Initialize the periodic SOAP descriptor
    periodic_soap = SOAP(
        species=atoms_to_calculate,
        r_cut=r_cut,
        n_max=n_max,
        l_max=l_max,
        periodic=True,
        sparse=False
    )

    # Calculate SOAP vectors for each atom type
    soap_atoms = {}
    for atom in atoms_to_calculate:
        atom_positions = gro.positions[gro.symbols == atom]
        soap_atoms[atom] = periodic_soap.create(gro, centers=atom_positions)

    # Count the number of atoms per atom type
    atom_type = atoms_one_molecule.types
    unique, counts = np.unique(atom_type, return_counts=True)
    atoms_count = dict(zip(unique, counts))

    # Split the SOAP vectors for all molecules
    soap_all_molecules = {}
    for a in atoms_to_average:
        soap_all_molecules[a] = [
            soap_atoms[a][i:i+atoms_count[a]] for i in range(0, len(soap_atoms[a]), atoms_count[a])
        ]

    # Sum SOAP vectors for each atom type in each molecule
    sum_all_molecules = []
    for molecule_idx in range(number_molecules):
        sum_all_atoms_one_molecule = []

        for atom in atoms_to_average:
            sum_soap = np.zeros(len(soap_all_molecules[atom][molecule_idx][0]))
            soap_length_per_molecule=len(soap_all_molecules[atom][molecule_idx][0])
            for val in soap_all_molecules[atom][molecule_idx]:
                sum_soap += val

            sum_all_atoms_one_molecule.append(sum_soap)

        sum_all_molecules.append(sum_all_atoms_one_molecule)

    # Compute the average SOAP vector per molecule
    average_per_molecule = []
    for i in range(number_molecules):
        per_molecule_atoms = sum_all_molecules[i]
        sum_vecs = np.zeros(soap_length_per_molecule)

        for vec in per_molecule_atoms:
            sum_vecs += vec

        av_vecs = sum_vecs / molecule_length
        average_per_molecule.append(av_vecs)

    return average_per_molecule

def generate_and_save_soap_vectors(base_directory, save_directory=None, phase=None, save_npz=True, r_cut=7.0, n_max=10, l_max=6, heavy_atom_averaging=False):
    """
    This function generates SOAP vectors for all files within the given base directory.
    Optionally, it can process files within a specific phase (folder) if provided.
    The SOAP vectors can be saved as numpy arrays in an .npz file in the specified save directory.
    
    Parameters:
    base_directory (str): The base directory containing phase folders.
    save_directory (str): The directory where the SOAP vectors should be saved (default is None, which doesn't save).
    phase (str): The specific phase (folder) to process (default is None, which processes all phases).
    save_npz (bool): Whether to save the SOAP vectors as .npz files (default is True).
    r_cut (float): Cutoff radius for SOAP descriptor.
    n_max (int): Maximum number of radial basis functions.
    l_max (int): Maximum degree of spherical harmonics.
    heavy_atom_averaging (bool): Flag to enable heavy atom averaging.
    
    Returns:
    dict: A dictionary with phase names as keys and lists of SOAP vectors as values.
    """

    # Determine which directories to process
    phase_dirs = [phase] if phase else glob.glob(base_directory + '*/')
    
    for phase_dir in phase_dirs:

        # Extract the phase name for saving the file
        phase_name = phase_dir.rstrip('/').split('/')[-1]
        
        # Update pattern to match .gro files within the phase folder
        pattern = phase_dir + '*.gro'
        
        # Use glob to find all matching filenames
        file_list = glob.glob(pattern)
        
        # Sort the filenames based on the 'geo-' number
        file_list.sort(key=lambda x: int(x.split('-')[-1].split('ps')[0]))
        
        # Generate SOAP vectors for each file
        soap_per_phase=[]

        for f in file_list:
            soap_per_frame=calculate_average_per_molecule(f, 
                    r_cut=r_cut, 
                    n_max=n_max, 
                    l_max=l_max, 
                    heavy_atom_averaging=heavy_atom_averaging) 
            soap_per_phase.append(soap_per_frame)
        
        soap_vectors=np.array(soap_per_phase)
    

        # Save the numpy array of SOAP vectors to the specified directory if save_npz is True
        if save_npz and save_directory:
            np.savez_compressed(f"{save_directory}/{phase_name}_SOAP_vectors.npz", soap_vectors)

        soap_vectors=None

# Main part
if __name__ == '__main__':
    # Parse command-line arguments
    args = parse_arguments()
    
    # Set the directory variables manually
   # script_dir = '/storage/nas_scr/shared/groups/valsson/Kriti-Runs/Crystal_Project/SOAP_PCA/SOAP-water/SOAP_all_cutoff/SOAP_cutoff_'+str(args.r_cut)
    #script_dir=os.path.dirname(os.path.abspath(__file__))
    #os.chdir(script_dir)
    frames_directory = args.frames_directory
    save_npz = args.save_directory
    os.makedirs(save_npz, exist_ok=True)
    r_cut=args.r_cut

    # Generate and save SOAP vectors with parsed command-line arguments
    generate_and_save_soap_vectors(
        base_directory=frames_directory,
        save_directory=save_npz,
        r_cut=r_cut,
        n_max=args.n_max,
        l_max=args.l_max,
        heavy_atom_averaging=args.heavy_atom_averaging
    )

