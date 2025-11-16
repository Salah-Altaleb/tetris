from board import Direction, Rotation, Action
from random import Random
import time

# score for: - (max_height * 1) - (holes * 8) + (cleared_lines * 2) - (bumpiness * 1) - (average_height * 3) = 18608 (19169 on leaderboard)
# score for: - (max_height * 1) - (holes * 42) + (cleared_lines * 10) - (bumpiness * 2) - (average_height * 2) = 18657
class Player:
    def choose_action(self, board):
        """
        Two-step lookahead: choose S1 that maximizes combined score of S1 + best S2.
        """
        best_score = -float('inf')
        best_actions = [Direction.Drop]

        # Loop over all possible moves for current piece (S1)
        for score_s1, actions_s1, board_s1 in self.possible_moves(board):
            #print("Evaluating S1 with score:", score_s1)
            #print("Actions for S1:", actions_s1)
            # If there is no next piece, fallback to 1-step
            if board_s1.place_next_block is None:
                #print("No next piece, using S1 score only")
                combined_score = score_s1
            else:
                # Look at all possible moves for next piece (S2)
                #print("Evaluating possible S2 moves...")
                best_score_s2 = -float('inf')
                s2_moves = self.possible_moves(board_s1)
                s2_moves.sort(key=lambda m: m[0], reverse=True)
                best2 = max(1, len(s2_moves) // 4)
                for score_s2, _, _ in s2_moves[:best2]:
                    #print("S1 score:", score_s1, "S2 score:", score_s2)
                    if score_s2 > best_score_s2:
                        best_score_s2 = score_s2
                #print("Best S2 score for this S1:", best_score_s2)
                combined_score = score_s1 + best_score_s2
                #print("Combined S1 + best S2 score:", combined_score)

            # Update if this S1 + best S2 combo is better
            if combined_score > best_score:
                best_score = combined_score
                best_actions = actions_s1
            #print("Chosen actions for this turn:", best_actions)
            #print("Selected best score:", best_score)

        # Yield actions for visual execution
        for action in best_actions:
            yield action


    def possible_moves(self, board):
        """
        Generate all possible moves for the current falling piece.
        Returns a list of tuples: (score, actions, resulting_board)
        """
        moves = []

        shape = board.falling.shape

        if shape == "O":
            rotation_limit = 1
        elif shape in ("I", "S", "Z"):
            rotation_limit = 2
        else:
            rotation_limit = 4


        for num_rotations in range(rotation_limit):
            # Clone board and apply rotation
            rot_sandbox = board.clone()
            for _ in range(num_rotations):
                rot_sandbox.falling.rotate(Rotation.Clockwise, rot_sandbox)

            # Determine valid horizontal shift range
            left_x = rot_sandbox.falling.left
            right_x = rot_sandbox.falling.right
            min_shift = -left_x
            max_shift = board.width - 1 - right_x

            for shift in range(min_shift, max_shift + 1):
                sandbox = board.clone()
                # Apply rotations
                for _ in range(num_rotations):
                    sandbox.falling.rotate(Rotation.Clockwise, sandbox)
                # Apply horizontal shift
                if shift < 0:
                    sandbox.falling.move(Direction.Left, sandbox, abs(shift))
                elif shift > 0:
                    sandbox.falling.move(Direction.Right, sandbox, shift)
                # Drop the piece
                sandbox.move(Direction.Drop)

                score = self.evaluate_board(sandbox)

                # Build actions: rotate, shift, drop
                actions = [Rotation.Clockwise] * num_rotations
                if shift < 0:
                    actions += [Direction.Left] * abs(shift)
                elif shift > 0:
                    actions += [Direction.Right] * shift
                actions.append(Direction.Drop)

                moves.append((score, actions, sandbox))

        return moves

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
        score = - (max_height * 6) - (holes * 40) + (cleared_lines * 3) - (bumpiness * 3) - (average_height * 10)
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
