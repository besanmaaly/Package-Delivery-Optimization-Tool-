#Besan Maaly 1222776 Abeer Hussein 1220425
#sec 3
import random
import math
import tkinter as tk ##for user interface
from tkinter import messagebox
import time #imported for time function 
import matplotlib.pyplot as plt #imported for plot


# Define constants for the Genetic Algorithm
POPULATION_SIZE = 50  
MUTATION_RATE = 0.01  
GENERATIONS = 500  
 
# Define constants for the Simulated Annealing 
INITIAL_TEMP = 1000  
COOLING_RATE = 0.95 
STOPPING_TEMP = 1    
NUMBER_OF_ITERATIONS_PER_TEMP = 100   

# Package Class
class Package:
    def __init__(self, id, x, y, weight, priority):
        self.id = id
        self.x = x
        self.y = y
        self.weight = weight
        if priority < 1 or priority > 5:##check the priority 
            raise ValueError("Priority must be between 1 and 5.")##as exit
        self.priority = priority

# Vehicle Class
class Vehicle:
    def __init__(self, id, capacity):
        self.id = id
        self.capacity = capacity
        self.packages = []       # list of Package objects
        self.package_ids = []    # list of package ID
        self.current_weight = 0  # track current total weight


    def __str__(self):# return string representation of the Vehicle object
        return f"Vehicle(id={self.id}, capacity={self.capacity}, packages={len(self.packages)})"


    def can_add_package(self, package):
        return self.current_weight + package.weight <= self.capacity

    def add_package(self, package):
        if self.can_add_package(package):
            self.packages.append(package)
            self.package_ids.append(package.id)
            self.current_weight += package.weight
            return True
        return False

    def clear_packages(self):
        self.packages = []
        self.package_ids = []
        self.current_weight = 0

# Function to calculate Euclidean distance
def euclidean_distance(loc1, loc2):
    return math.sqrt((loc1[0] - loc2[0])**2 + (loc1[1] - loc2[1])**2)

# generate initial solution by assigning packages to vehicles according to the biggest weight and the highest priority
def generate_initial_solution(vehicles, packages):
    packages_sorted = sorted(packages, key=lambda p: (p.priority, -p.weight))    
    for vehicle in vehicles:
        vehicle.clear_packages()
        
    unassigned = []
    for package in packages_sorted:
        assigned = False
        for vehicle in vehicles:
            if vehicle.add_package(package):
                assigned = True
                break
        if not assigned:
            unassigned.append(package)
    return vehicles, unassigned

# Calculate total distance sum for all vehicles route
def calculate_total_distance(vehicles):
    total_distance = 0
    shop = (0, 0)
    for vehicle in vehicles:
        route = [shop] + [(pkg.x, pkg.y) for pkg in vehicle.packages] + [shop]
        dist = 0
        for i in range(len(route)-1):    # -1  because its the distance between 2 distination , the last one has no route with anything 
            dist += euclidean_distance(route[i], route[i+1])
        total_distance += dist
    return total_distance

# Generate neighbor solution by moving one package randomly between vehicles (for Simulated Annealing)
def generate_neighbor_solution(vehicles):
    # make a copy for the vehicles list 
    new_vehicles = []
    for v in vehicles:   
        nv = Vehicle(v.id, v.capacity)
        nv.packages = v.packages.copy()
        nv.package_ids = v.package_ids.copy()
        nv.current_weight = v.current_weight
        new_vehicles.append(nv)
    
    # choose a random package from a random nonempty vehicle
    non_empty_vehicles = [v for v in new_vehicles if v.packages] 
    if len(non_empty_vehicles) < 1: # if there is no packages in any vehicle
        return new_vehicles
    from_vehicle = random.choice(non_empty_vehicles) 
    package = random.choice(from_vehicle.packages)

    # try to move package to a different vehicle
    possible_vehicles = [v for v in new_vehicles if v != from_vehicle and v.can_add_package(package)] # list of the other possible vehicles to receive the package 
    if possible_vehicles:  
        to_vehicle = random.choice(possible_vehicles) 
        from_vehicle.packages.remove(package)     
        from_vehicle.package_ids.remove(package.id)
        from_vehicle.current_weight -= package.weight
        to_vehicle.packages.append(package)
        to_vehicle.package_ids.append(package.id)
        to_vehicle.current_weight += package.weight
    return new_vehicles

# find  the probability to accept the neighbor solution 
def acceptance_probability(current_cost, new_cost, temperature):
    if new_cost < current_cost:
        return 1.0    #100%
    else:
        return math.exp((current_cost - new_cost) / temperature) 

# simulated annealing to find the best solution and the best cost 
def simulated_annealing(vehicles, packages, INITIAL_TEMP,COOLING_RATE, STOPPING_TEMP ,NUMBER_OF_ITERATIONS_PER_TEMP ):
    current_vehicles, unassigned = generate_initial_solution(vehicles, packages) # generate an initial solution
    current_cost = calculate_total_distance(current_vehicles)  # find the cost of the initial solution
    # make the current solution to be the best solution
    best_vehicles = current_vehicles
    best_cost = current_cost

    temperature = INITIAL_TEMP
    while temperature > STOPPING_TEMP:
        for _ in range(NUMBER_OF_ITERATIONS_PER_TEMP):   
            new_vehicles = generate_neighbor_solution(current_vehicles)    # generate a neighbor solution
            new_cost = calculate_total_distance(new_vehicles)  # find the cost of the neighbor solution 

            if acceptance_probability(current_cost, new_cost, temperature) > random.random(): # if the probability of the neighbor accepted make it the current 
                current_vehicles = new_vehicles 
                current_cost = new_cost

            if current_cost < best_cost:   
                best_vehicles = current_vehicles
                best_cost = current_cost

        temperature *= COOLING_RATE

    return best_vehicles, best_cost

##### GA functions###

def solution_with_priority(assignment, vehicles, packages):#distubut the Packages by priority
    for vehicle in vehicles:
        vehicle.clear_packages()
    # Order the packages with 1 as high priority
    sorted_indices = sorted(range(len(packages)), key=lambda i: packages[i].priority)

    for pi in sorted_indices:#assign with priority
        pkg = packages[pi]
        assigned_vi = assignment[pi]

        if assigned_vi >= 0 and vehicles[assigned_vi].can_add_package(pkg):
            vehicles[assigned_vi].add_package(pkg)
        else:
            for vi in range(len(vehicles)):
                if vehicles[vi].can_add_package(pkg):#if the package not fit with capacity loop for the other vehicls
                    vehicles[vi].add_package(pkg)
                    break
    return vehicles

def is_valid_assignment(assignment, vehicles, packages):
    for vi in range(len(vehicles)):
        total_weight = sum(packages[pi].weight for pi, assigned_vi in enumerate(assignment) if assigned_vi == vi)
        ##enumerate to return and know the vihcal id 
        if total_weight > (vehicles[vi].capacity):#not accepited 
            return False
    return True

def fitness(assignment, vehicles, packages):
    vehicles = solution_with_priority(assignment.copy(), vehicles, packages)
    if not is_valid_assignment(assignment, vehicles, packages):
        return float('inf')  # exceeded capacity 
    total_distance = calculate_total_distance(vehicles) 
    return total_distance

def generate_priority_based_assignment(vehicles, packages):
    assignment = [-1] * len(packages)##initialy -1 
    vehicles_capacity = [v.capacity for v in vehicles]
    vehicles_load = [0] * len(vehicles)##initaly 0
    # sort pkgs by priority (1 highest) and weight less then distance later
    sorted_indices = sorted(range(len(packages)), key=lambda i: (packages[i].priority, -packages[i].weight))
    for i in sorted_indices:
        pkg = packages[i]
        pkg_pos = (pkg.x, pkg.y)##position (x,y)
        best_vi = -1
        best_metric = float('inf')

        for vi in range(len(vehicles)):
            if vehicles_load[vi] + pkg.weight <= vehicles_capacity[vi]:
                last_pos = (vehicles[vi].packages[-1].x, vehicles[vi].packages[-1].y) if vehicles[vi].packages else (0, 0)
                ##else return 
                dist = euclidean_distance(last_pos, pkg_pos)
                if dist < best_metric:
                    best_vi = vi
                    best_metric = dist

        if best_vi != -1:##not assigned
            assignment[i] = best_vi
            vehicles_load[best_vi] += pkg.weight
        else:
            print(f"The package praiority {pkg.priority} And weight{pkg.weight} not take due to capacity")

    return assignment

def generate_initial_population(vehicles, packages, population_size):
    population = []
    for K in range(population_size): # reset vehicles to avoid interference.
        copied_vehicles = [Vehicle(v.id,v.capacity) for v in vehicles]
        assignment = generate_priority_based_assignment(copied_vehicles, packages)#By priority
        population.append(assignment)##add to population
    return population

def repair_assignment(assignment, vehicles, packages):
    vehicles_capacity = [v.capacity for v in vehicles]
    vehicles_load = [0]*len(vehicles)##list initialy zeres
    new_assignment = [-1]*len(assignment)##list initialy -1(unassign)
    # By priority
    sorted_indices = sorted(range(len(packages)), key=lambda i: (packages[i].priority, -packages[i].weight))
    
    for i in sorted_indices:
        w = packages[i].weight
        best_vi = -1
        min_load = float('inf')
        for vi in range(len(vehicles)):
            if vehicles_load[vi] + w <= vehicles_capacity[vi]:
                if vehicles_load[vi] < min_load:
                    best_vi = vi
                    min_load = vehicles_load[vi]
        if best_vi != -1:
            new_assignment[i] = best_vi
            vehicles_load[best_vi] += w
    return new_assignment

def crossover(parent1, parent2):
    point = random.randint(1, len(parent1)-1)#return # from 1 to #of parent1-1
    child = parent1[:point] + parent2[point:]#point = random.randint(1, len(parent1)-1) chose rwndomly
    return child

def mutate(assignment, mutation_rate, vehicles, packages):
    for i in range(len(assignment)):
        if random.random() < mutation_rate:
            assignment[i] = random.randint(0, len(vehicles)-1)##return random number between 0 and #(vehicles)-1
    assignment = repair_assignment(assignment, vehicles, packages)
    return assignment

def genetic_algorithm(vehicles, packages, POPULATION_SIZE, MUTATION_RATE, GENERATIONS):
    population = generate_initial_population(vehicles, packages, POPULATION_SIZE)
    best_assignment = None
    best_fitness = float('inf')#initialy inf
    for K in range(GENERATIONS):
        population.sort(key=lambda x: fitness(x, vehicles, packages))
        if fitness(population[0], vehicles, packages) < best_fitness:
            best_fitness = fitness(population[0], vehicles, packages)
            best_assignment = population[0]

        next_generation = population[:2]##take the first 2 elements from the population 
        while len(next_generation) < POPULATION_SIZE:
            parent1, parent2 = random.sample(population[:10], 2)#random selection from top 10 in population
            child = crossover(parent1, parent2)
            child = mutate(child, MUTATION_RATE, vehicles, packages)#take the child 
            next_generation.append(child)
        population = next_generation
    best_vehicles = solution_with_priority(best_assignment, vehicles, packages)#choose the best one insted of the priority 
    return best_vehicles, best_fitness

# User Interface
class DeliveryApp:
    def __init__(self, root):
        self.root = root    
        self.root.title("Package Delivery Optimization")

        # Inputs
        tk.Label(root, text="Number of Vehicles:").grid(row=0, column=0) # label box
        self.num_vehicles_entry = tk.Entry(root)        # text box 
        self.num_vehicles_entry.grid(row=0, column=1)   # the location of the text box 
        self.num_vehicles_entry.insert(0, "2")      # default value

        tk.Label(root, text="Vehicle Capacity (kg):").grid(row=1, column=0)
        self.vehicle_capacity_entry = tk.Entry(root)
        self.vehicle_capacity_entry.grid(row=1, column=1)
        self.vehicle_capacity_entry.insert(0, "100")   # default value

        tk.Label(root, text="Packages (weight,priority,x,y) comma separated:").grid(row=2, column=0, columnspan=2)
        self.packages_entry = tk.Entry(root, width=50)    # text box can have 50 characters 
        self.packages_entry.grid(row=3, column=0, columnspan=2)    # merge two columns togather colmn0 and 1   ,  in the middle of the screen  
        self.packages_entry.insert(0, "30,4,10,10;40,3,20,20;50,2,30,30;60,1,40,40")   # default value

        tk.Label(root, text="Algorithm (SA or GA):").grid(row=4, column=0)
        self.algorithm_entry = tk.Entry(root)
        self.algorithm_entry.grid(row=4, column=1)
        self.algorithm_entry.insert(0, "SA")     # default value

        # Button to run optimization
        self.run_button = tk.Button(root, text="Run Optimization", command=self.run_optimization)
        self.run_button.grid(row=5, column=0, columnspan=2)  # in the middle of the screen 
       
       
        tk.Label(root, text="Done by Besan Maaly and Abeer Salah").grid(row=6, column=0)

        # Output text box
        self.output_text = tk.Text(root, height=30, width=100)
        self.output_text.grid(row=7, column=0, columnspan=2)

    def run_optimization(self):
        try:
            num_vehicles = int(self.num_vehicles_entry.get())
            vehicle_capacity = int(self.vehicle_capacity_entry.get())
            vehicles = [Vehicle(i, vehicle_capacity) for i in range(num_vehicles)]   # generate vehicle for each capacities


            algorithm = self.algorithm_entry.get().strip().upper()
            if algorithm not in ('SA', 'GA'):
                messagebox.showerror("Input Error", "Algorithm must be 'SA' or 'GA'.")
                return

            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(tk.END, f"Running {algorithm} optimization...\n")
            

            if algorithm == "SA":
                packages_input = self.packages_entry.get().strip()#for input information(weight,p,x,y)
                packages = []
                if packages_input:
                    package_tokens = packages_input.split(';')
                    for token in package_tokens:
                        w, p, x, y = token.split(',')
                        pkg = Package(None, int(x), int(y), float(w), int(p))##set ID with none 
                        packages.append(pkg)#list of packages
                    start_time = time.time() #start time 
                    solution_vehicles, cost = simulated_annealing(vehicles, packages, INITIAL_TEMP,COOLING_RATE, STOPPING_TEMP,NUMBER_OF_ITERATIONS_PER_TEMP)
                    plot_routes(solution_vehicles)
                    end_time = time.time()  # end time 
                    elapsed_timeSA = end_time - start_time #execution time for SA 
                    self.output_text.insert(tk.END, f"SA execution time: {elapsed_timeSA:.4f} seconds\n\n")
                else:
                    messagebox.showerror("Input Error", "Please input packages.")
                    return

            elif algorithm == "GA":
                packages_input = self.packages_entry.get().strip()
                print("Input read:", packages_input)
                if not packages_input:
                    messagebox.showerror("Input Error", "Please input packages.")
                    return
                packages = []
                package_tokens = packages_input.split(';')
                for token in package_tokens:
                    w, p, x, y = token.split(',')
                    pkg = Package(None, int(x), int(y), float(w), int(p))
                    packages.append(pkg)

                start_time = time.time()#start time 
                max_capacity = max(vehicle.capacity for vehicle in vehicles)
                unassignable = [p for p in packages if p.weight > max_capacity]
                assignable = [p for p in packages if p.weight <= max_capacity]
                if not assignable:
                    cost = 0.0
                    solution_vehicles = vehicles
                    self.output_text.insert(tk.END, "No assignable packages found. All packages exceed vehicle capacity.\n\n")
                else:
                    solution_vehicles, cost = genetic_algorithm(vehicles, assignable,POPULATION_SIZE, MUTATION_RATE, GENERATIONS)
                    plot_routes(solution_vehicles)

                end_time = time.time()#end time 
                elapsed_timeGA = end_time - start_time#execuition time for GA
                self.output_text.insert(tk.END, f"GA execution time: {elapsed_timeGA:.4f} seconds\n\n")
                if not assignable:
                    self.output_text.insert(tk.END, "No assignable packages found. All packages exceed vehicle capacity.\n\n")
                    return

    # print the output into UI
            self.output_text.insert(tk.END, f"Total distance traveled: {cost:.2f} km\n\n")
            for i, vehicle in enumerate(solution_vehicles):
                    self.output_text.insert(tk.END, f"Vehicle {i+1} (Capacity: {vehicle.capacity} kg, Load: {vehicle.current_weight} kg):\n")
                    if vehicle.packages:
                        for pkg in vehicle.packages:
                            self.output_text.insert(tk.END,
                                f"  Package weight: {pkg.weight} kg, priority: {pkg.priority}, destination: {pkg.x},{pkg.y}\n")
                    else:
                        self.output_text.insert(tk.END, "  No packages assigned.\n")
                    self.output_text.insert(tk.END, "\n")

            assigned_package_keys = set((p.x, p.y, p.weight, p.priority) for v in solution_vehicles for p in v.packages) #using tuple
            unassigned = [p for p in packages if (p.x, p.y, p.weight, p.priority) not in assigned_package_keys]

            if unassigned:
                self.output_text.insert(tk.END, "Unassigned Packages (due to capacity or constraints):\n")
                for pkg in unassigned:
                    destination = (pkg.x, pkg.y)
                    self.output_text.insert(tk.END,
                            f"  Weight: {pkg.weight} kg, priority: {pkg.priority}, destination: {destination}\n")
            else:
                self.output_text.insert(tk.END, "All packages assigned successfully.\n")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")

##Function for plot

def plot_routes(vehicles, depot=(0, 0)):
    colors = ['r', 'g', 'b', 'c', 'm', 'y', 'k']  
    plt.figure(figsize=(8, 6))
    plt.scatter(*depot, c='black', marker='X', s=100, label='Depot')

    for i, vehicle in enumerate(vehicles):#return vehicles with id's
        color = colors[i % len(colors)]
        x_points = [depot[0]]
        y_points = [depot[1]]

        for pkg in vehicle.packages:
            x_points.append(pkg.x)
            y_points.append(pkg.y)

        x_points.append(depot[0])#index new x
        y_points.append(depot[1])#index new y

        plt.plot(x_points, y_points, color=color, label=f'Vehicle {i+1}')
        plt.scatter(x_points[1:-1], y_points[1:-1], c=color)

    plt.title("Vehicle Delivery Plot")
    plt.xlabel("X ")
    plt.ylabel("Y ")
    plt.legend()
    plt.grid(True)
    plt.show()

def main():
    # Run the application
    root = tk.Tk()
    app = DeliveryApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()