#change_hat(Hats.Dinosaur_Hat) 
change_hat(Hats.Brown_Hat)

# the idea for the dinosaur is to move up in one column and down in another until
# - you can't move any longer (i.e. tail is in the way)
# - the apple to its side
# then the dino does a loop by going left / right to (x == max), moves one north, then moves back again
# in theory, even big dinos should be able to survive that
# also we eat apples
# IT IS IMPORTANT THAT THE LOOP TO THE RIGHT ALWAYS STARTS AT EVEN (or odd) SO THE DINO
# WILL NOT DIE TO ITS TAIL

def move_to_x(x):
	while (get_pos_x() < x):
		move(East)
	while (get_pos_x() > x):
		move(West)
		
def move_to_y(y):
	while (get_pos_y() < y):
		move(North)
	while (get_pos_y() > y):
		move(South)

def move_and_measure(direction, next_x, next_y):
	move(direction)
	if get_entity_type() == Entities.Apple:
		next_x, next_y = measure()
	return next_x, next_y
	
def move_and_measure_to_x(x, next_x, next_y):
	while (get_pos_x() < x):
		if (not can_move(East)):
			break
		next_x, next_y = move_and_measure(East, next_x, next_y)
	while (get_pos_x() > x):
		if (not can_move(West)):
			break
		next_x, next_y = move_and_measure(West, next_x, next_y)
	return next_x, next_y

def move_and_measure_to_y(y, next_x, next_y):
	while (get_pos_y() < y):
		if (not can_move(North)):
			break
		next_x, next_y = move_and_measure(North, next_x, next_y)
	while (get_pos_y() > y):
		if (not can_move(South)):
			break
		next_x, next_y = move_and_measure(South, next_x, next_y)
	return next_x, next_y
		
		
def next_even_detour(detours, start_y, next_y):
	# even == left column == up
	result = next_y
	
	for d in detours:
		d_even = d % 2 == 0
		# we select only odd values if next_y is odd (and same for even)
		if ((d_even) and (d > start_y)):
			result = min(result, d)
			
	return result
	
	
def next_odd_detour(detours, start_y, next_y):
	# odd == right column == down
	result = next_y
	
	for d in detours:
		d_even = d % 2 == 0
		# we select only odd values if next_y is odd (and same for even)
		if ((not d_even) and (d < start_y)):
			result = max(result, d)
			
	return result
		
		
size = get_world_size()
up_x = (size / 2)
down_x = up_x + 1

move_to_x(up_x)

change_hat(Hats.Dinosaur_Hat)
next_x, next_y = measure()

detours = []
next_detour = 0
apples = 0

while True:
	next_even_y = (next_y // 2) * 2  # see screaming above
	next_odd_y = next_even_y + 1
	
	# at this point, we should always be in the up or down column
	current_x = get_pos_x()
	current_y = get_pos_y()
	
	if (current_x == up_x):
		next_even_y = next_even_detour(detours, current_y, next_even_y)
		direction = North
		# we are moving up, even if the apple is below us
		if (current_y > next_even_y or next_x > current_x):
			target_y = size - 1
			apple_catcher_x = down_x
		else:
			target_y = next_even_y
			apple_catcher_x = 0
					
	if (current_x == down_x):
		next_even_y = next_odd_detour(detours, current_y, next_odd_y)
		direction = South
		# we are moving down, even if the apple is below us
		if (current_y < next_odd_y or next_x < current_x):
			target_y = 0
			apple_catcher_x = up_x
		else:
			target_y = next_odd_y
			apple_catcher_x = size - 1
	
	# move north until apple / end of board
	next_x, next_y = move_and_measure_to_y(target_y, next_x, next_y)
	
	# move to catch apple / flip lanes
	next_x, next_y = move_and_measure_to_x(apple_catcher_x, next_x, next_y)
	
	# if we are not in the up and down lanes, then move back
	if (can_move(direction)):
		next_x, next_y = move_and_measure(direction, next_x, next_y)
		next_x, next_y = move_and_measure_to_x(current_x, next_x, next_y)
		apples = apples + 1
		
		
	# add detour if we are too long
	if (apples % size == 0):
		detours.append(len(detours))
