import random
import statistics
import itertools
import threading
from concurrent.futures import ProcessPoolExecutor

from game import get_move, Board
from alg import fitness
from live_plot import LiveGenerationPlot

class Generation():
    def __init__(self, generations=100, population=100, max_mutation_rate=.2, reproduce_percent=.05 , avg_game_length=10):
       self.generations = generations
       self.population = population
       self.max_mutation_rate = max_mutation_rate
       self.reproduce_percent = reproduce_percent
       self.avg_game_length = avg_game_length
       self.plot = LiveGenerationPlot(title="Chickens Saved By Top Creatures Per Generation")
       # Created once and reused across generations -- spawning a fresh pool
       # every generation would add avoidable process-startup overhead.
       self.executor = ProcessPoolExecutor(max_workers=8)

    def begin(self):
        # Run the (slow) genetic algorithm loop on a background thread so it
        # never blocks the GUI. The main thread is left free to run
        # matplotlib's event loop via self.plot.show(), which is what keeps
        # the window responsive no matter how long a generation takes.
        worker = threading.Thread(target=self._train, daemon=True)
        worker.start()
        self.plot.show()  # blocks main thread; must be called last

    def _train(self):
        gen = [Creature() for i in range(self.population)]
        for i in range(self.generations):
            gen = self.run_generation(gen)
        self.executor.shutdown()

    def run_generation(self, gen):
        print('run_generation')

        # Evaluates all creatures across the 8-process pool -- true
        # parallelism across CPU cores, since run_game is pure computation
        # and threads would just take turns on one core (GIL).
        creature_scores = list(self.executor.map(
            run_game, gen, itertools.repeat(self.avg_game_length)
        ))
        
        top_creatures = sorted(creature_scores, reverse=True)[:int(self.reproduce_percent * self.population)]
        print(list([sc] for sc, chick in top_creatures))
        self.plot.update(list(sc for sc, chick in top_creatures))

        new_pop = []
        for i in range(self.population):
            new_pop.append(self.mate(random.choice(top_creatures)[1], random.choice(top_creatures)[1]))
        
        for c in top_creatures:
            genes = map(lambda x: round(x, 4), c[1].genes)
            print(c[0], '- - - - - - - - - - - - - -  ')
            for pair in itertools.batched(genes, 2):
                print(pair)

        
        return new_pop

    def mate(self, creature1, creature2):
        genes = [random.choice(pair) + true_random() * self.max_mutation_rate for pair in zip(creature1.genes, creature2.genes)]
        return Creature(genes)


def run_game(creature, avg_game_length):
    score_list = [] # list of scores - list of # of chickens saved across games
    for i in range(avg_game_length):
        board = Board()
        genes = creature.genes
        game_running = True
        while game_running:
            move = get_move(board) # gets the given game piece
            if move:
                moves = board.get_all_options(move)
                scores = [fitness(new_board, genes) for new_board in moves] # gets fitness scores for each possible move
                board = sorted(zip(scores, moves), reverse=True)[0][1] # sorts moves and scores and takes the best one
                board.save_chickens() # saves chickens if possible
                #board.pretty_print()
            else:
                game_running = move
        score_list.append(board.saved) # adds game's total amount of saved chickens to list.
    # cv = statistics.stdev(score_list) / statistics.mean(score_list)
    return (statistics.median(score_list), creature)

class Creature(Generation):
    def __init__(self, genes=None, num_genes=12):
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