import sys
import statistics

from alg2 import run_game, Creature

if __name__ == '__main__':
    genes = [0.024326568293448272, -0.2595355118480835, 1.1280844102565108, 0.43232390378956703, 0.23244933576784785, -0.3710598187550002]
    l = [run_game(Creature(genes), 10)[0] for i in range(100)]
    print(statistics.mean(l))
    