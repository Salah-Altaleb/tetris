from board import Direction, Rotation, Action
from random import Random
import time

# score for: - (max_height * 1) - (holes * 8) + (cleared_lines * 2) - (bumpiness * 1) - (average_height * 3) = 18608 (19169 on leaderboard)
class Player:
    def choose_action(self, board):
        """
        Loop over next block placements and find optimal combined
        score.
        """

        best_score = -float('inf')
        best_tiebreak = None
        best_actions = [Direction.Drop]

        for num_rotations in range(4):
            # Clone board and apply rotation
            rot_sandbox = board.clone()
            for _ in range(num_rotations):
                rot_sandbox.falling.rotate(Rotation.Clockwise, rot_sandbox)

            # Determine valid horizontal shift range for this rotated block
            left_x = rot_sandbox.falling.left
            right_x = rot_sandbox.falling.right
            min_shift = -left_x
            max_shift = board.width - 1 - right_x

            # Try all valid horizontal shifts
            for shift in range(min_shift, max_shift + 1):
                sandbox = board.clone()

                # Apply the same number of rotations to match orientation
                for _ in range(num_rotations):
                    sandbox.falling.rotate(Rotation.Clockwise, sandbox)

                # Apply horizontal shift
                if shift < 0:
                    sandbox.falling.move(Direction.Left, sandbox, abs(shift))
                elif shift > 0:
                    sandbox.falling.move(Direction.Right, sandbox, shift)

                # Drop the piece
                sandbox.move(Direction.Drop)

                # Evaluate board
                score = self.evaluate_board(sandbox)

                # Tiebreak: prefer smaller horizontal shift, then fewer rotations
                tiebreak = (abs(shift), num_rotations)

                if score > best_score or (score == best_score and (best_tiebreak is None or tiebreak < best_tiebreak)):
                    best_score = score
                    best_tiebreak = tiebreak

                    # Build actions: rotate, then shift, then drop
                    actions = []
                    actions += [Rotation.Clockwise] * num_rotations
                    if shift < 0:
                        actions += [Direction.Left] * abs(shift)
                    elif shift > 0:
                        actions += [Direction.Right] * shift
                    actions.append(Direction.Drop)
                    best_actions = actions

                    #print(f"New best -> score: {best_score}, rotation: {num_rotations}, shift: {shift}, actions: {best_actions}")

        # Yield chosen actions one by one for smooth visual execution
        #print(f"Final chosen actions: {best_actions} (score {best_score})")
        for action in best_actions:
            # time.sleep(0.05)
            yield action



    def evaluate_board(self, sandbox):
        """
        A simple heuristic:
        Prioritse clearing multiple lines at once.
        If lower score is better, we can use the bomb and discard by checking
        if the score resulting from those actions is better than the best normal move. 

        Adjust weights using random search.
        """
        max_height = self.get_max_height(sandbox)
        holes = self.count_holes(sandbox)
        cleared_lines = self.lines_cleared(sandbox)
        bumpiness = self.bumpiness(sandbox)
        average_height = self.average_height(sandbox)

        # max_height → lower is better
        # holes → fewer is better
        # bumpiness → lower is better
        # average_height → lower is better
        # lines_cleared → more is better
        score = - (max_height * 2) - (holes * 42) + (cleared_lines * 12) - (bumpiness * 2) - (average_height * 4)
        return score

    def count_holes(self, board):
        holes = 0
        for x in range(board.width):
            filled = False
            for y in range(board.height):
                if (x, y) in board.cells:
                    filled = True
                elif filled:
                    holes += 1
        return holes

    def lines_cleared(self, board):
        cleared = getattr(board, "last_removed_lines", 0)
        return cleared
    
    def bumpiness(self, board):
        bumpiness = 0
        heights = self.column_heights(board)
        for i in range(len(heights) - 1):
            bumpiness += abs(heights[i] - heights[i + 1])
        return bumpiness

    def column_heights(self, board):
        heights = []
        for x in range(board.width):
            col_height = 0
            for y in range(board.height):
                if (x, y) in board.cells:
                    col_height = board.height - y
                    break
            heights.append(col_height)
        return heights

    def average_height(self, board):
        heights = self.column_heights(board)
        return sum(heights) / len(heights)

    def get_max_height(self, board):
        heights = self.column_heights(board)
        return max(heights)

class RandomPlayer(Player):
    def __init__(self, seed=None):
        self.random = Random(seed)

    def print_board(self, board):
        print("--------")
        for y in range(board.height):
            s = ""
            for x in range(board.width):
                if (x,y) in board.cells:
                    s += "#"
                else:
                    s += "."
            print(s, y)
                

            

    def choose_action(self, board):
        self.print_board(board)
        time.sleep(0.5)
        if self.random.random() > 0.97:
            # 3% chance we'll discard or drop a bomb
            return self.random.choice([
                Action.Discard,
                Action.Bomb,
            ])
        else:
            # 97% chance we'll make a normal move
            return self.random.choice([
                Direction.Left,
                Direction.Right,
                Direction.Down,
                Rotation.Anticlockwise,
                Rotation.Clockwise,
            ])


SelectedPlayer = Player
