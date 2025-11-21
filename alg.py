import random
import statistics
from game import get_move, Board

def test_eval_edges1():
    board = Board()
    board.board[0][0] = 1
    board.board[0][2] = 1
    assert eval_edges(board) == 3

def eval_edges(board):
    count = 0
    for y, row in enumerate(board.board):
        for x, item in enumerate(row):
            if item != 0:
                if x == 5:
                    count += 1
                if y == 5:
                    count += 1
                if x == 0:
                    count += 1
                if y == 0:
                    count += 1
    return count

def test_eval_matching_adjacent1():
    board = Board()
    board.board[1][1] = 1
    board.board[2][1] = 1
    assert eval_matching_adjacent(board) == 1

def test_eval_matching_adjacent2():
    board = Board()
    board.board[1][1] = 1
    board.board[2][1] = 1
    board.board[3][1] = 1
    board.board[1][2] = 2
    board.board[1][3] = 2
    assert eval_matching_adjacent(board) == 3

def eval_matching_adjacent(board):
    count = 0
    for y, row in enumerate(board.board):
        for x, item in enumerate(row):
            if item != 0:
                if x != 5:
                    if board.get(x + 1, y) == item:
                        count += 1
                if y != 5:
                    if board.get(x, y + 1) == item:
                        count += 1
    return count

def test_eval_matching_seperated1():
    board = Board()
    board.board[1][1] = 1
    board.board[2][1] = 3
    board.board[3][1] = 1
    assert eval_matching_seperated(board) == 0

def test_eval_matching_seperated2():
    board = Board()
    board.board[1][1] = 1
    board.board[3][1] = 1
    assert eval_matching_seperated(board) == 1

def eval_matching_seperated(board):
    count = 0
    for y, row in enumerate(board.board):
        for x, item in enumerate(row):
            if item != 0:
                if x < 4:
                    if board.get(x + 2, y) == item and board.get(x + 1, y) == 0:
                        count += 1
                if y < 4:
                    if board.get(x, y + 2) == item and board.get(x, y + 1) == 0:
                        count += 1
    return count

def test_eval_hole1():
    ones = [[1] * 6 for i in range(6)]
    ones[1][1] = 0
    board = Board(ones)
    assert eval_hole(board) == 1

def test_eval_hole2():
    ones = [[1] * 6 for i in range(6)]
    ones[0][0] = 0
    board = Board(ones)
    assert eval_hole(board) == 1

def test_eval_hole3():
    ones = [[1] * 6 for i in range(6)]
    ones[5][0] = 0
    board = Board(ones)
    assert eval_hole(board) == 1

def eval_hole(board):
    count = 0
    for y, row in enumerate(board.board):
        for x, item in enumerate(row):
            possible = 0
            check = 0
            if item == 0:
                if x != 0:
                    possible += 1
                    if board.get(x - 1, y) != 0:
                        check += 1
                if x != 5:
                    possible += 1
                    if board.get(x + 1, y) != 0:
                        check += 1
                if y != 0:
                    possible += 1
                    if board.get(x, y - 1) != 0:
                        check += 1
                if y != 5:
                    possible += 1
                    if board.get(x, y + 1) != 0:
                        check += 1
        
            if possible == check and possible != 0:
                count += 1
    return count

def test_eval_contrasting_adjacent():
    board = Board()
    board.board[1][1] = 1
    board.board[2][1] = 2
    board.board[2][2] = 1
    board.board[1][2] = 2
    assert eval_contrasting_adjacent(board) == 4

def eval_contrasting_adjacent(board):
    count = 0
    for y, row in enumerate(board.board):
        for x, item in enumerate(row):
            if item != 0:
                if x != 0:
                    if board.get(x - 1, y) != item and board.get(x - 1, y) != 0:
                        count += 1
                if y != 0:
                    if board.get(x, y - 1) != item and board.get(x, y - 1) != 0:
                        count += 1
    return count

def eval_count_chickens(board):
    return board.count_chickens()

# Define a fitness function
def fitness(board, weights):
    edges_score = eval_edges(board)
    contrasting_score = eval_contrasting_adjacent(board)
    matching_adjacent_score = eval_matching_adjacent(board)
    matching_seperated_score = eval_matching_seperated(board)
    chickens_count_score = eval_count_chickens(board)
    hole_score = eval_hole(board)
    total = 0
    total += edges_score * weights[0]
    total += contrasting_score * weights[1]
    total += matching_adjacent_score * weights[2]
    total += matching_seperated_score * weights[3]
    # total -= chickens_count_score * weights[4]
    total += hole_score * weights[5]
    return total

# def play_game(creature, iterations):
#     full_seq = []
#     for z in range(iterations):
#         board = Board()
#         sequence = []
#         i = 0
#         while board.get_num_options() != 0:
#             i += 1
#             options = board.get_all_options(get_move(board))
#             scores = [(fitness(opt, creature), opt, index) for index, opt in enumerate(options)]
#             best_score, board, index = max(scores, key=lambda x: x[0])
#             board = board.save_chickens()
#             sequence.append(board)
#         full_seq.append(i)
#     return full_seq

def show_game(sequence):
    for board in sequence:
        board.pretty_print()
        input()

def mutate(creature1, creature2, rate):
    new_genes1 = [gene + (random.randint(0, 2) - 1) * (rate / gene) for gene in creature1]
    new_genes2 = [gene + (random.randint(0, 2) - 1) * (rate / gene) for gene in creature2]
    new_pairs = zip(new_genes1, new_genes2)
    return [random.choice(pair) for pair in new_pairs]

# def algorithm():
#     population_size = 100
#     generations = 100
#     mutation_rate = 0.001
#     reproduction_fraction = 10

#     population = [[random.random() for i in range(6)] for z in range(population_size)]

#     for gen in range(generations):
#         outcomes = []
#         for pop in population:
#             sequence = play_game(population[0], 5)
#             outcomes.append((sequence, pop))
        
#         outcomes.sort(reverse=True)
#         top_n = outcomes[:int(population_size/(100/reproduction_fraction))]
#         print([moves for moves, genes in top_n], top_n[0][1])

#         population = []
#         for i in range(population_size):
#             p1 = random.choice(top_n)[1]
#             p2 = random.choice(top_n)[1]
#             population.append(mutate(p1, p2, mutation_rate))
#     print(top_n[0])

            

# if __name__ == '__main__':
#     algorithm()