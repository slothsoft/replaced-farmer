# change_hat(Hats.Dinosaur_Hat)
change_hat(Hats.Brown_Hat)

# The idea for the dinosaur is to move up in one column and down in another until
# - you can't move any longer (i.e. the tail is in the way)
# - the apple is to its side
# Then the dino does a loop by going left / right to (x == max), moves one north,
# then moves back again.
# In theory, even big dinos should be able to survive that.
# Also we eat apples.
# IT IS IMPORTANT THAT THE LOOP TO THE RIGHT ALWAYS STARTS AT EVEN (or odd)
# SO THE DINO WILL NOT DIE TO ITS TAIL.


def dino_time():
	# Constants
	size = get_world_size()
	up_x = size // 2
	down_x = up_x + 1
	next_detour_at = size

	# Start sequence: move to correct position and become the dino
	def move_to_x(x):
		while get_pos_x() < x:
			move(East)
		while get_pos_x() > x:
			move(West)

	move_to_x(up_x)
	change_hat(Hats.Dinosaur_Hat)

	# Shared state. Lists can be modified by nested functions without nonlocal.
	measured = measure()
	next_x = [measured[0]]
	next_y = [measured[1]]
	apples = [0]
	detours = []
	next_detour_at = 2 * size - 7
	
	target_y = 0
	apple_catcher_x = 0

	def move_and_measure(direction):
		move(direction)
		if get_entity_type() == Entities.Apple:
			next_x[0], next_y[0] = measure()
			apples[0] = apples[0] + 1

	def move_and_measure_to_x(x):
		while get_pos_x() < x:
			if not can_move(East):
				break
			move_and_measure(East)

		while get_pos_x() > x:
			if not can_move(West):
				break
			move_and_measure(West)

	def move_and_measure_to_y(y):
		while get_pos_y() < y:
			if not can_move(North):
				break
			move_and_measure(North)

		while get_pos_y() > y:
			if not can_move(South):
				break
			move_and_measure(South)

	def next_even_detour(detours, start_y, target_y):
		# Even == left column == up
		result = target_y
		for d in detours:
			d_even = d % 2 == 0
			if d_even and d >= start_y:
				result = min(result, d)
		return result

	def next_odd_detour(detours, start_y, target_y):
		# Odd == right column == down
		result = target_y
		for d in detours:
			d_even = d % 2 == 0
			if (not d_even) and d <= start_y:
				result = max(result, d)
		return result

	while True:
		
		if (not (can_move(North) or can_move(South) or can_move(East) or can_move(West))):
			# if we are here and cannot move: we are finished with the snake game
			change_hat(Hats.Brown_Hat)
			break
		
		
		next_even_y = (next_y[0] // 2) * 2  # see screaming above
		next_odd_y = next_even_y + 1

		# At this point, we should always be in the up or down column
		current_x = get_pos_x()
		current_y = get_pos_y()

		if current_x == up_x:
			direction = North
			# We are moving up, even if the apple is below us
			if current_y > next_even_y or next_x[0] > current_x:
				target_y = size - 1
				apple_catcher_x = down_x
			else:
				target_y = next_even_y
				apple_catcher_x = 0
			original_target_y = target_y
			target_y= next_even_detour(detours, current_y, target_y)
			
			if target_y != original_target_y:
				apple_catcher_x = 0

		if current_x == down_x:
			direction = South
			# We are moving down, even if the apple is below us
			if current_y < next_odd_y or next_x[0] < current_x:
				target_y = 0
				apple_catcher_x = up_x
			else:
				target_y = next_odd_y
				apple_catcher_x = size - 1
			original_target_y = target_y
			target_y = next_odd_detour(detours, current_y, target_y)
			
			if target_y != original_target_y:
				apple_catcher_x = size - 1
			
		# Move north/south until apple / end of board
		move_and_measure_to_y(target_y) 

		# Move to catch apple / flip lanes
		move_and_measure_to_x(apple_catcher_x)

		# If we are not in the up and down lanes, then move back
		if can_move(direction):
			move_and_measure(direction)
			move_and_measure_to_x(current_x)

		# Add detour if we are too long
		if (apples[0] >= next_detour_at):
			detours.append(len(detours))
			# the first detour should be at around 2 * size, and then every size
			next_detour_at = next_detour_at + size - 3


while True:
	dino_time()
