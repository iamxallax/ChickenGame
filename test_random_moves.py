import random
import statistics

from game import get_move, Board

def run_game():
    score_list = [] # list of scores - list of # of chickens saved across games
    moves_list = []
    for i in range(10):
        num_moves = 0
        board = Board()
        game_running = True
        while game_running:
            num_moves += 1
            move = get_move(board) # gets the given game piece
            if move:
                moves = board.get_all_options(move)
                board = random.choice(moves)
                board.save_chickens() # saves chickens if possible
                #board.pretty_print()
            else:
                game_running = move
        score_list.append(board.saved) # adds game's total amount of saved chickens to list.
        moves_list.append(num_moves)
    # cv = statistics.stdev(score_list) / statistics.mean(score_list)
    return [statistics.median(score_list), statistics.median(moves_list)]

if __name__ == "__main__":
    print(run_game())