import numpy as np
from Polymer import macroMolecule

def main():
    print('Polymer Program')
    Degree_input = input("Degree of Polymerization (1000)?:")
    number_molecule_input = input("Number of Molecules(50)?:")

    N = int(Degree_input) if Degree_input else 1000
    num_molecules = int(number_molecule_input) if number_molecule_input else 50

    print('Metrics for',num_molecules ,'molecules of degree of polymerization =' ,N,)

    centers = []
    end_to_end = []
    radius_of_gyration = []
    chain_lengths = []

    for _ in range(num_molecules): #Chatgpt helped a lot with typos and syntax
        mol = macroMolecule(N)
        mol.freelyJointedChainModel()

        centers.append(mol.centerOfMass)
        end_to_end.append(mol.endToEndDistance)
        radius_of_gyration.append(mol.radiusOfGyration)
        chain_lengths.append(mol.N)

        x_sum = 0
        y_sum = 0
        z_sum = 0

    for c in centers:
        x_sum += c.x
        y_sum += c.y
        z_sum += c.z

    n = len(centers)

    avg_x_sum = x_sum / n
    avg_y_sum = y_sum / n
    avg_z_sum = z_sum / n

    end_to_end_avg = sum(end_to_end) / len(end_to_end)
    end_to_end_std = np.std(end_to_end)

    radius_gyration_avg = sum(radius_of_gyration) / len(radius_of_gyration)
    radius_gyration_std = np.std(radius_of_gyration)

    Mn = np.mean(chain_lengths) #Chat GPT helped with this as i had forgotten this concept from Material science
    Mw = np.mean([n**2 for n in chain_lengths])/Mn
    PDI = Mw/Mn

    print(f"Avg. Center of Mass (nm) =, {avg_x_sum*1e9:.3f}, {avg_y_sum*1e9:.3f}, {avg_z_sum*1e9:.3f},")
    print("End-to-end distance (μm):")
    print(f"    Average = {end_to_end_avg*1e6:.3f}")
    print(f"    Std. Dev. = {end_to_end_std*1e6:.3f}")
    print("Radius of gyration (μm):")
    print(f"    Average = {radius_gyration_avg*1e6:.3f}")
    print(f"    Std. Dev. = {radius_gyration_std*1e6:.3f}")
    print(f"PDI = {PDI:.2f} ")


if __name__ == '__main__':
    main()