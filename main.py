# size = 22x22, so there are 11 elements
seedCycle = [
	Entities.Carrot,
	Entities.Carrot,
	Entities.Carrot,
	Entities.Carrot,
	Entities.Pumpkin,
	Entities.Pumpkin,
	Entities.Pumpkin,
	Entities.Pumpkin,
	Entities.Cactus,
	Entities.Cactus,
	Entities.Cactus,
	Entities.Cactus,
	Entities.Sunflower,
	Entities.Sunflower,
	Entities.Sunflower,
	Entities.Sunflower,
]

# ---------------------------------------------------------------------
# Solve the maze with either the right-hand-rule or left-hand-rule
# ---------------------------------------------------------------------

def solve_maze(right):
	dir = North
	right_of = { North:East, East:South, South:West, West:North }
	left_of = { East:North, South:East, West:South, North:West }
	steps = 0
	
	if (right):
		change_hat(Hats.Gray_Hat)
	else:
		change_hat(Hats.Green_Hat)
		temp = right_of
		right_of = left_of
		left_of = temp
	
	while(get_entity_type() == Entities.Hedge):
		if(not can_move(dir)):
			dir = right_of[dir] 
		else:
			move(dir)
			dir = left_of[dir] 
		
		# spawn new drones that follow the left-hand-rule instead of right-hand-rule
		if (num_drones() < max_drones() and steps == 23):	
			spawn_drone(solve_maze, not right)
			
		steps = steps + 1
		
	if (can_harvest()):
		harvest()
		
# Wait for the main drone to spawn the maze, then solve
def wait_for_it():
	while(get_entity_type() != Entities.Hedge):
		do_a_flip()
	solve_maze(random() > 0.5)
	
	
# --------------------------------------------------
# The worker drones move North and plant and harvest
# --------------------------------------------------
	
def worker_drone(seedType):
	change_hat(Hats.Green_Hat)
	
	while True:
		entityType = get_entity_type()
		
		if (entityType == Entities.Hedge):
			# so we are in a Maze
			solve_maze(False)
			break
		
		if (can_harvest()):
			harvest()
				
		if get_ground_type() != Grounds.Soil:
			till()
			
		if not plant(seedType):
			plant(Entities.Grass)
					
		if num_items(Items.Water) > 0 and get_water() <= 0.75:
			use_item(Items.Water)
			
		if (can_move(North)):	
			move(North)
		else:
			# if we cannot move, we are in a maze
			solve_maze(False)
			break
		
		# break if we are at the top, which we could remove for (drone count == columns count)
		# but for drone (count < columns) count some columns would not be used
		# and for drone (count > columns) count work would not be even
		if (get_pos_y() == 0):
			break
		
		
# ----------------------------------
# This is the code of the main drone
# ----------------------------------

cycle = 0		
size = get_world_size()
needed_substance = size * 2**(num_unlocked(Unlocks.Mazes) - 1)
change_hat(Hats.Purple_Hat)
cycles_until_maze = size * 13 # we try to farm as long as possible to not waste

# if we are already in a maze, we need to solve it first
entityType = get_entity_type()
if (entityType == Entities.Hedge):
	solve_maze(True)


while True:
	# first use all Weird_Substance from inventory and collect the gold
	while (num_items(Items.Weird_Substance) >= needed_substance):
		# if we plant all drone children before making a maze, it's going to
		# be easier to find the treasure
		while (num_drones() < max_drones()):
			spawn_drone(wait_for_it)
			move(East)
			move(North)
			if (random() > 0.5):
				move(North)
		
		if get_ground_type() != Grounds.Soil:
			till()
		plant(Entities.Bush)
		use_item(Items.Weird_Substance, needed_substance)
		solve_maze(True)
		clear()
		
	# start the actual farming
	while True:
		entityType = get_entity_type()
				
		# after at least x complete cycles, we are able to go to a maze
		if cycle > cycles_until_maze and entityType == Entities.Bush and num_items(Items.Weird_Substance) >= needed_substance:
			use_item(Items.Weird_Substance, needed_substance)
			solve_maze(True)
			clear()
			cycle = 0
			break	
					
		if (num_drones() < max_drones()):
			spawn_drone(worker_drone, seedCycle[cycle % len(seedCycle)])
			
			if (can_move(East)):	
				move(East)
				cycle = cycle + 1
			
		else:
			# right now we can't do anything, so see if we can be useful otherwise
			if num_items(Items.Fertilizer) > 0:
				use_item(Items.Fertilizer)
			else:
				# nope we can't
				pet_the_piggy()
	
