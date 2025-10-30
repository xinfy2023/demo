import time

class PerformanceCounter:
    def __init__(self):
        self.reset()

    def reset(self):
        self.nodes = 0
        self.q_nodes = 0
        self.tt_probes = 0
        self.tt_hits = 0
        self.tt_cutoffs = 0
        self.beta_cutoffs = 0
        self.prunes = 0
        self.start_ts = None
        self.end_ts = None

    def start(self):
        self.start_ts = time.perf_counter()

    def end(self):
        self.end_ts = time.perf_counter()

    @property
    def elapsed(self):
        if self.start_ts is None:
            return 0.0
        t = self.end_ts or time.perf_counter()
        return max(0.0, t - self.start_ts)

    def summary(self):
        e = self.elapsed
        nps = (self.nodes / e) if e > 0 else 0
        return {
            'nodes': self.nodes,
            'q_nodes': self.q_nodes,
            'tt_probes': self.tt_probes,
            'tt_hits': self.tt_hits,
            'tt_cutoffs': self.tt_cutoffs,
            'beta_cutoffs': self.beta_cutoffs,
            'prunes': self.prunes,
            'elapsed_sec': e,
            'nps': nps,
        }
