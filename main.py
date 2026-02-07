import numpy as np
import matplotlib.pyplot as plt
import random 
from mpl_toolkits.mplot3d import Axes3D
def calculate_mfp(height,particle_type='proton'):
    """
    Calculating the average free path in the atmosphere using the ETH Zürich formula.
    ARGS:
        height (float or np.ndarray): Height(s) in kilometers.
    """
    #constants
    #starting temperature
    T0 = 288.15 #K
    #starting pressure
    P0 = 1013.25 #hPa
    #temperature lapse rate
    lapse_rate = 0.0065 #K/m
    heightm=height*1000
    #calculate temperature at given height
    if height<=11:
        T=T0-(lapse_rate*heightm)
    elif height<=20:
        T=216.65
    else:
        T = 216.65 + 0.001 * (heightm - 20000)
    #calculate pressure at given height
    if height <= 11:
        # TROPOSPHERE
        P = P0 * (T / T0)**(9.81 / (287 * lapse_rate))
    elif height <= 20:
        # LOWER STRATOSPHERE
        # At 11 km boundary
        T_11km = T0 - (lapse_rate * 11000)
        P_11km = P0 * (T_11km / T0)**(9.81 / (287 * lapse_rate))
        
        # Exponential decrease in isothermal layer
        H_scale = 287 * T / 9.81  # Scale height (m)
        P = P_11km * np.exp(-(heightm - 11000) / H_scale)
    
    else:
        # UPPER STRATOSPHERE
        # At 20 km boundary
        T_11km = T0 - (lapse_rate * 11000)
        P_11km = P0 * (T_11km / T0)**(9.81 / (287 * lapse_rate))
        
        T_20km = 216.65 
        H_scale_20 = 287 * T_20km / 9.81
        P_20km = P_11km * np.exp(-(20000 - 11000) / H_scale_20)
        
        lapse_rate_upper = 0.001 
        P = P_20km * (T / T_20km)**(-9.81 / (287 * lapse_rate_upper))
    #calculate mfp
    mfp= 0.033916 * (T**1.23) / P
    factors = {
        'proton': 1.0,
        'neutron': 0.85,
        'pion': 0.75,
        'electron': 0.1  
    }
    factor=factors.get(particle_type.lower(), 1.0)
    mfp=mfp*factor
    return mfp

#def simulate_particle_path(start_height=100,initial_energy_GeV = 1000,step_size=50):
    """
    Simulate the path of a cosmic ray particle through the atmosphere.
    ARGS:
        start_height (float): Starting height in kilometers.
        initial_energy_GeV (float): Initial energy of the particle in GeV.
        step_size (float): Step size in meters.
    """
    # current_height = start_height
    # current_energy = initial_energy_GeV
    # path=[]
    # x_offset=0
    # y_offset=0
    # #how many air molecules have we collided with
    # collision_count=0
    # #if energy drops below this treshold, we stop the simulation
    # energy_treshold=0.1
    # print("Starting simulation at height:",start_height,"km with energy:",initial_energy_GeV,"GeV")
    # while current_height > 0 and current_energy > energy_treshold:
    #     new_mfp=calculate_mfp(current_height)
    #     #calculate collision probability
    #     collision_probability = 1 - np.exp(-step_size / new_mfp)
    #     if random.random()<collision_probability:
    #         collision_count+=1
    #         theta = np.random.exponential(scale=0.1) 
    #         phi = random.uniform(0, 2 * np.pi)
    #         #coordinate offsets due to scattering
    #         lateral_deviation = step_size * np.tan(theta)
    #         x_offset += lateral_deviation * np.cos(phi)
    #         y_offset += lateral_deviation * np.sin(phi)
    #         #energy loss between 1% and 10%
    #         energy_loss_fraction = random.uniform(0.01, 0.10)
    #         energy_lost = current_energy * energy_loss_fraction
    #         current_energy -= energy_lost
    #         if collision_count % 10 == 0:
    #             print(f"At height {current_height:.2f} km: Collision {collision_count}, Energy lost: {energy_lost:.2f} GeV, New energy: {current_energy:.2f} GeV")
    #     total_offset = np.sqrt(x_offset**2 + y_offset**2)
    #     path.append((current_height, x_offset, y_offset, current_energy, total_offset))
    #     current_height -= (step_size / 1000.0)
    # if current_energy <= energy_treshold:
    #     print("Particle energy dropped below treshold. Simulation ended.")
    # else:
    #     print("Particle reached the ground. Simulation ended.")
    #return path,collision_count 

def simulate_air_shower(start_height=100, initial_energy_GeV=1000, step_size=50, max_particles=1000):

    all_paths = []
    active_particles = [[start_height, 0, 0, initial_energy_GeV, 'proton', 0, 0, 0, -1.0]]

    particle_counts = {
        'proton': 1,
        'neutron': 0,
        'pion': 0,
        'muon': 0,
        'electron': 0,
        'photon': 0
    }

    min_energies = {
        'proton': 1.0,
        'pion': 0.3,
        'muon': 0.1,
        'electron': 0.01,
        'photon': 0.01
    }

    total_particles_created = 1
    max_generation = 0

    while active_particles and total_particles_created < max_particles:

        curr_h, curr_x, curr_y, curr_e, p_type, generation, dir_x, dir_y, dir_z = active_particles.pop()
        max_generation = max(max_generation, generation)
        path = []
        min_e = min_energies.get(p_type, 0.1)

        while curr_h > 0 and curr_e > min_e:

            mfp = calculate_mfp(curr_h, particle_type=p_type)
            collision_probability = 1 - np.exp(-step_size / mfp)

            path.append((curr_h, curr_x, curr_y, curr_e, p_type))

            if random.random() < collision_probability:

                theta = np.random.exponential(scale=0.03)
                phi = random.uniform(0, 2*np.pi)

                scatter_x = np.sin(theta) * np.cos(phi)
                scatter_y = np.sin(theta) * np.sin(phi)
                scatter_z = np.cos(theta)

                dir_x = 0.995 * dir_x + 0.005 * scatter_x
                dir_y = 0.995 * dir_y + 0.005 * scatter_y
                dir_z = 0.995 * dir_z + 0.005 * scatter_z
                norm = np.sqrt(dir_x**2 + dir_y**2 + dir_z**2)
                dir_x, dir_y, dir_z = dir_x/norm, dir_y/norm, dir_z/norm

               
                energy_loss = curr_e * random.uniform(0.1, 0.3)
                curr_e -= energy_loss

                
                if p_type == 'proton' and curr_e > 5:

                    n_pions = int(5 + 2*np.log10(curr_e))
                    energy_per_pion = energy_loss / n_pions

                    for _ in range(n_pions):
                        if total_particles_created >= max_particles:
                            break

                        if random.random() < 0.33:
                          
                            for _ in range(2):
                                active_particles.append([
                                    curr_h, curr_x, curr_y,
                                    energy_per_pion/2, 'photon',
                                    generation+1, dir_x, dir_y, dir_z
                                ])
                                particle_counts['photon'] += 1
                                total_particles_created += 1
                        else:
                            active_particles.append([
                                curr_h, curr_x, curr_y,
                                energy_per_pion, 'pion',
                                generation+1, dir_x, dir_y, dir_z
                            ])
                            particle_counts['pion'] += 1
                            total_particles_created += 1

                elif p_type == 'pion' and curr_e > 0.2:

                    if random.random() < 0.95:
                        muon_energy = curr_e * 0.8
                        active_particles.append([
                            curr_h, curr_x, curr_y,
                            muon_energy, 'muon',
                            generation+1, dir_x, dir_y, dir_z
                        ])
                        particle_counts['muon'] += 1
                        total_particles_created += 1

                
                elif p_type == 'muon':
                    curr_e *= 0.995 

              
                elif p_type == 'photon' and curr_e > 0.05:
                    if random.random() < 0.7:
                        for _ in range(2):
                            active_particles.append([
                                curr_h, curr_x, curr_y,
                                curr_e/2, 'electron',
                                generation+1, dir_x, dir_y, dir_z
                            ])
                            particle_counts['electron'] += 1
                            total_particles_created += 1

               
                elif p_type == 'electron' and curr_e > 0.1:
                    if random.random() < 0.6:
                        photon_energy = curr_e * 0.4
                        curr_e -= photon_energy
                        active_particles.append([
                            curr_h, curr_x, curr_y,
                            photon_energy, 'photon',
                            generation+1, dir_x, dir_y, dir_z
                        ])
                        particle_counts['photon'] += 1
                        total_particles_created += 1

            curr_x += step_size * dir_x
            curr_y += step_size * dir_y
            curr_h += step_size * dir_z / 1000.0

        if len(path) > 5:
            all_paths.append(path)

    statistics = {
        'total_particles': total_particles_created,
        'particle_counts': particle_counts,
        'max_generation': max_generation,
        'total_paths': len(all_paths),
        'initial_energy': initial_energy_GeV
    }

    return all_paths, statistics


                
def plot_air_shower(all_paths, statistics):
    """
    Visualize the air shower with all particle paths.
    
    ARGS:
        all_paths (list): List of all particle paths
        statistics (dict): Simulation statistics
    """
    fig = plt.figure(figsize=(15, 5))
    colors = {
        'proton': 'red',
        'neutron': 'orange',
        'pion': 'blue',
        'muon': 'green',
        'electron': 'purple',
        'photon': 'yellow'
    }
    ax1 = fig.add_subplot(131, projection='3d')
    for path in all_paths:
        if len(path) > 1:
            h = [p[0] for p in path]
            x = [p[1] for p in path]
            y = [p[2] for p in path]
            p_type = path[0][4]
            
            ax1.plot(x, y, h, color=colors.get(p_type, 'gray'),
                    alpha=0.5, linewidth=0.8)
    
    ax1.set_xlabel('X Offset (m)')
    ax1.set_ylabel('Y Offset (m)')
    ax1.set_zlabel('Height (km)')
    ax1.set_title(f'3D Air Shower\n({statistics["total_particles"]} particles)')
    
    # 2. Side View (X-Z plane)
    ax2 = fig.add_subplot(132)
    for path in all_paths:
        if len(path) > 1:
            h = [p[0] for p in path]
            x = [p[1] for p in path]
            p_type = path[0][4]
            
            ax2.plot(x, h, color=colors.get(p_type, 'gray'),
                    alpha=0.5, linewidth=0.8)
    
    ax2.set_xlabel('X Offset (m)')
    ax2.set_ylabel('Height (km)')
    ax2.set_title('Side View (X-Z Plane)')
    ax2.grid(True, alpha=0.3)
    
    # Add legend
    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], color=color, lw=2, label=ptype.capitalize())
        for ptype, color in colors.items()
        if statistics['particle_counts'][ptype] > 0
    ]
    ax2.legend(handles=legend_elements, loc='best', fontsize=8)
    
    # 3. Statistics Panel
    ax3 = fig.add_subplot(133)
    ax3.axis('off')
    
    stats_text = f"""
    AIR SHOWER STATISTICS
    {'='*40}

    Initial Energy: {statistics['initial_energy']:.0f} GeV
    Total Particles: {statistics['total_particles']}
    Max Generation: {statistics['max_generation']}
    Total Paths: {statistics['total_paths']}

    PARTICLE DISTRIBUTION:
    {'-'*40}
    """
    for p_type, count in statistics['particle_counts'].items():
        if count > 0:
            pct = (count / statistics['total_particles']) * 100
            stats_text += f"\n{p_type.capitalize():12s}: {count:5d} ({pct:5.1f}%)"
    
    ax3.text(0.1, 0.9, stats_text, transform=ax3.transAxes,
            fontsize=10, verticalalignment='top', fontfamily='monospace',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
    
    plt.suptitle('Cosmic Ray Air Shower Cascade', fontsize=16, fontweight='bold')
    plt.tight_layout()
    plt.show()

# def plot_particle_path(path):
#     """
#     Plot the particle path in 3D.
#     """
#     height=np.array([p[0] for p in path])
#     x_offset=np.array([p[1] for p in path])
#     y_offset=np.array([p[2] for p in path])
#     energy=np.array([p[3] for p in path])
#     total_offset=np.array([p[4] for p in path])
#     fig = plt.figure(figsize=(13, 10))
#     ax1=fig.add_subplot(221)
#     sc1 = ax1.scatter(x_offset, height, c=energy, cmap='plasma', s=3, alpha=0.6)
#     ax1.set_xlabel('X Offset (m)')
#     ax1.set_ylabel('Height (km)')
#     ax1.set_title('Particle Path in X-Z Plane')
#     ax1.grid(True,alpha=0.3)
#     cbar1 = plt.colorbar(sc1, ax=ax1,label='Energy (GeV)')
#
#     ax2=fig.add_subplot(222,projection='3d')
#     sc2 = ax2.scatter(y_offset, height, c=energy, cmap='plasma', s=3, alpha=0.6)
#     ax2.plot(x_offset,y_offset,height, 'b-', alpha=0.3, linewidth=0.5)
#     ax2.set_xlabel('Y Offset (m)')
#     ax2.set_ylabel('Height (km)')
#     ax2.set_zlabel('Total Offset (m)')
#     ax2.set_title('3D Particle Path')
#     max_range = max(height.max()-height.min(), 
#                     abs(x_offset).max()*2, 
#                     abs(y_offset).max()*2)
#     ax2.set_box_aspect([1, 1, 2])
#     ax3=fig.add_subplot(223)
#     ax3.plot(height, energy, 'r-', linewidth=2, label='Enerji')
#     ax3.fill_between(height, energy, alpha=0.3, color='red')
#     ax3.set_xlabel('Height (km)')
#     ax3.set_ylabel('Energy (GeV)')
#     ax3.set_title('Particle Energy vs Height')
#     ax3.grid(True,alpha=0.3)
#     ax3.invert_xaxis()
#     if len(energy)>0:
#         energy_loss=energy_loss_pct = ((energy[0] - energy[-1]) / energy[0]) * 100
#         ax3.text(0.05, 0.95, f'Total Energy Loss: {energy_loss:.2f}%', transform=ax3.transAxes, fontsize=10,verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.5))
#     ax4=fig.add_subplot(224)
#     ax4.plot(height, total_offset, 'g-', linewidth=2, label='Lateral Deviation')
#     ax4.fill_between(height, total_offset, alpha=0.3, color='green')
#     ax4.set_xlabel('Height (km)')
#     ax4.set_ylabel('Total Lateral Deviation (m)')
#     ax4.set_title('Lateral Deviation vs Height')
#     ax4.grid(True,alpha=0.3)
#     ax4.invert_xaxis()
#     max_offset=total_offset.max()
#     final_offset=total_offset[-1] if len(total_offset)>0 else 0
#     ax4.text(0.05, 0.95, f'Max Lateral Deviation: {max_offset:.1f} m\nFinal Lateral Deviation: {final_offset:.1f} m', transform=ax4.transAxes, fontsize=10,verticalalignment='top', bbox=dict(boxstyle='round', facecolor='white', alpha=0.5))
#     plt.suptitle('Cosmic Ray Particle Air Shower Simulation', fontsize=16)
#     plt.tight_layout()
#     plt.show()

if __name__ == "__main__":
    
    print("="*70)
    print("AIR SHOWER SIMULATION (WITH PARTICLE CASCADE)")
    print("="*70)
    
    # 2. Air shower simulation with cascades
    all_paths, shower_stats = simulate_air_shower(
        start_height=50,
        initial_energy_GeV=10000,  # Higher energy for more cascades
        step_size=100,
        max_particles=1000
    )
    
    if all_paths:
        plot_air_shower(all_paths, shower_stats)  