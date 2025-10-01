import random
import statistics

from game import get_move, Board
from alg import fitness

class Generation():
    def __init__(self, generations=100, population=100, mutation_rate=.1, reproduce_percent=.05 , avg_game_length=10):
       self.generations = generations
       self.population = population
       self.mutation_rate = mutation_rate
       self.reproduce_percent = reproduce_percent
       self.avg_game_length = avg_game_length

    def begin(self):
        gen = [Creature() for i in range(self.population)]

        for i in range(self.generations):
            gen = self.run_generation(gen)

    def run_generation(self, gen):
        print('run_generation')
        creature_scores = []

        for creature in gen:
            creature_scores.append(run_game(creature, self.avg_game_length))
        
        top_creatures = sorted(creature_scores, reverse=True)[:int(self.reproduce_percent * self.population)]

        new_pop = []
        for i in range(self.population):
            new_pop.append(self.mate(random.choice(top_creatures)[1], random.choice(top_creatures)[1]))
        
        for c in top_creatures:
            print(c[0], '  ', c[1].genes)
        
        return new_pop

    def mate(self, creature1, creature2):
        genes = [random.choice(pair) + true_random() * self.mutation_rate for pair in zip(creature1.genes, creature2.genes)]
        return Creature(genes)


def run_game(creature, avg_game_length):
    score_list = []
    for i in range(avg_game_length):
        board = Board()
        turns = 0
        genes = creature.genes
        game_running = True
        while game_running:
            move = get_move(board)
            turns += 1
            if move:
                moves = board.get_all_options(move)
                scores = [fitness(new_board, genes) for new_board in moves]
                board = sorted(zip(scores, moves), reverse=True)[0][1]
                board = board.save_chickens()
                #board.pretty_print()
            else:
                game_running = move
        score_list.append(turns)
    return (statistics.mean(score_list), creature)

                

                

class Creature(Generation):
    def __init__(self, genes=None, num_genes=6):
        self.genes = genes or ([true_random() for i in range(num_genes)])
        self.game_length = 0
    
    def __gt__(self, other):
        return True
    
    def __ls__(self, other):
        return True

def true_random():
    return (random.choice([-1, 1]) * random.random())


def score():
    pass

def score_edges():
    pass

if __name__ == '__main__':
    generation = Generation()
    generation.begin()