import random
import copy

class Board:
    def __init__(self, board=None, saved=None):
        self.board = board or [[0] * 6 for i in range(6)]
        self.saved = saved or 0
    
    def __gt__(self, other):
        return True
    
    def __ls__(self, other):
        return True
    
    def get(self, x, y):
        return self.board[y][x]

    def count_chickens(self):
        count = 0
        for row in self.board:
            for item in row:
                if item != 0:
                    count += 1
        return count


    def pretty_print(self):
        for row in self.board:
            for item in row:
                print(item, end=' ')
            print()

    def place(self, move:tuple, location:tuple):
        board_copy = copy.deepcopy(self.board)
        x, y = location
        board_copy[y][x] = move[0][0]
        if move[1] == 0:
            board_copy[y][x+1] = move[0][1]
        if move[1] == 1:
            board_copy[y-1][x] = move[0][1]
        
        return Board(board_copy, self.saved)

    def is_place_legal(self, move:tuple, location:tuple):
        x, y = location
        if self.board[y][x] == 0:
            if move[1] == 0:
                try:
                    if self.board[y][x+1] == 0:
                        return True
                except IndexError:
                    return False
            if move[1] == 1:
                if y - 1 < 0:
                    return False
                try: 
                    if self.board[y-1][x] == 0:
                        return True
                except IndexError:
                    return False
        return False

    def get_all_options(self, move):
        options = []
        for y in range(6):
            for x in range(6):
                if self.is_place_legal(move, (x, y)):
                    options.append(self.place(move, (x, y)))
        return options

    def get_num_options(self):
        count = 0
        for y, row in enumerate(self.board):
            for x, item in enumerate(row):
                if item == 0:
                    if x != 5:
                        if self.get(x + 1, y) == item:
                            count += 1
                    if y != 5:
                        if self.get(x, y + 1) == item:
                            count += 1
        return count

    def rotate_board(self):
        new_board = [[0 for _ in range(len(self.board[0]))] for _ in range(len(self.board))]
        for i in range(len(self.board)):
            for j in range(len(self.board[0])):
                new_board[i][j] = self.board[j][i]
        return new_board

    def save_chickens(self):
        save_list = []
        for i, row in enumerate(self.board):
            save_list += save_chickens_row(row, i)
        
        for i, row in enumerate(self.rotate_board()):
            for x, y in save_chickens_row(row, i):
                save_list.append((y, x))

        for y, x in save_list:
            self.saved += 1
            self.board[y][x] = 0

def save_chickens_row(row, index):
    save_list = []
    for i in range(len(row)):
        temp_list = []
        iterations = 0
        init = row[i]
        # temp_list.append((index, i))
        while iterations + i < len(row) and row[iterations + i] == init and init != 0:
            temp_list.append((index, i + iterations))
            iterations += 1
        if len(temp_list) >= 3:
            save_list += temp_list
    return save_list

def get_move(board):
    
    chickens = ['▪', '◂', '●', '◆']
    h = 0
    v = 0
    for y, row in enumerate(board.board):
        for x, item in enumerate(row):
            if item == 0:
                if x != 5:
                    if board.get(x + 1, y) == item:
                        h += 1
                if y != 5:
                    if board.get(x, y + 1) == item:
                        v += 1
    try:
        r = random.randint(1, h + v)
    except ValueError:
        return False
    return ([random.choice(chickens), random.choice(chickens)], 0 if r <= h else 1) 
    
def test_is_place_legal():
    board = Board()
    assert not board.is_place_legal(([1, 1], 0), (5, 0))
    assert not board.is_place_legal(([1, 1], 1), (0, 0))

def loop():
    board = Board()
    while True:
        board.pretty_print()
        move = get_move(board)
        print('Next piece is: ' + str(move))
        works = False
        while not works:
            rep = input('Give x, y (xy): ')
            x, y = int(rep[0]), int(rep[1])
            works = board.is_place_legal(move, (x, y))
        board = board.place(move, (x, y))
        board.save_chickens()
        print(board.saved)

if __name__ == '__main__':
    loop()