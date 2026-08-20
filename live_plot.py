"""
Thread-safe live-updating dot plot.

The key change from before: the plot's redraw is now driven by matplotlib's
own animation timer (FuncAnimation) running on the MAIN thread, completely
decoupled from your data-generating code. Your training loop runs in a
background thread and just drops new values into a queue -- it never touches
the GUI directly. This means the window stays responsive no matter how long
a generation takes to compute, because the GUI event loop is never blocked
waiting on your computation.

Usage:
    plot = LiveGenerationPlot(labels=["A", "B", "C", "D", "E"])

    def worker():
        for gen in range(50):
            new_values = get_new_generation_data()
            plot.update(new_values)   # thread-safe, just queues the data

    threading.Thread(target=worker, daemon=True).start()
    plot.show()   # BLOCKS on the main thread -- this is what keeps the
                  # window responsive. Call this last.
"""

import queue
import threading
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation


class LiveGenerationPlot:
    def __init__(self, labels=None, n_series=5, title="Value by Generation",
                 poll_interval_ms=100):
        self.n_series = n_series
        self.labels = labels or [f"Series {i+1}" for i in range(n_series)]

        self._queue = queue.Queue()
        self._lock = threading.Lock()

        self.fig, self.ax = plt.subplots(figsize=(9, 5))

        self.x_data = []
        self.y_data = [[] for _ in range(n_series)]

        self.lines = [
            self.ax.plot([], [], marker="o", label=self.labels[i])[0]
            for i in range(n_series)
        ]

        self.ax.set_xlabel("Generation")
        self.ax.set_ylabel("Value")
        self.ax.set_title(title)
        self.ax.legend(loc="upper left")
        self.ax.grid(True, alpha=0.3)

        # FuncAnimation drives redraws on its own timer on the main thread.
        # This is what keeps the window responsive -- it does NOT depend on
        # update() being called at any particular rate.
        self._anim = FuncAnimation(
            self.fig,
            self._drain_queue,
            interval=poll_interval_ms,
            cache_frame_data=False,
        )

    def update(self, new_values):
        """
        Call this from ANY thread (including a background worker thread).
        It just enqueues data -- it never touches matplotlib directly, so
        it's safe to call from a non-main thread.
        """
        if len(new_values) != self.n_series:
            raise ValueError(f"Expected {self.n_series} values, got {len(new_values)}")
        self._queue.put(list(new_values))

    def _drain_queue(self, _frame):
        """Runs on the main thread via FuncAnimation's timer. Pulls all
        pending generations off the queue and updates the plot."""
        updated = False
        while True:
            try:
                new_values = self._queue.get_nowait()
            except queue.Empty:
                break
            updated = True
            next_gen = len(self.x_data)
            self.x_data.append(next_gen)
            for i, val in enumerate(new_values):
                self.y_data[i].append(val)

        if updated:
            for i, line in enumerate(self.lines):
                line.set_data(self.x_data, self.y_data[i])
            self.ax.relim()
            self.ax.autoscale_view()

        return self.lines

    def show(self, block=True):
        """Call this last, from the main thread. This is what actually runs
        the GUI event loop -- your data-generating code should already be
        running in a background thread before this is called."""
        plt.show(block=block)


if __name__ == "__main__":
    import random
    import time

    plot = LiveGenerationPlot(labels=["Alpha", "Beta", "Gamma", "Delta", "Epsilon"])

    def worker():
        current = [50, 50, 50, 50, 50]
        for gen in range(50):
            current = [v + random.uniform(-5, 5) for v in current]
            plot.update(current)
            time.sleep(0.5)  # simulate a slow generation computation

    threading.Thread(target=worker, daemon=True).start()
    plot.show()
