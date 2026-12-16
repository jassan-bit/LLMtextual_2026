"""Measured billing inputs are mandatory. Count elapsed time from allocation."""
import math
import time

class Budget:
    def __init__(self,rate,balance,allocated_at,prior_units,remaining=174):
        now=time.time()
        if not all(math.isfinite(v) for v in (rate,balance,allocated_at,prior_units)):
            raise ValueError('Missing billing evidence')
        if not (0<rate and 0<balance and 0<=prior_units<40 and 0<allocated_at<=now
                and type(remaining) is int and 0<=remaining<=174):
            raise ValueError('Invalid billing inputs')
        self.rate=rate
        self.start=allocated_at
        self.prior=prior_units
        self.deadline=allocated_at+3600*min(40-prior_units,balance)/rate
        self.projected=prior_units+rate*((now-allocated_at)+2*4746.17*remaining/174)/3600
        if self.projected>40 or self.projected-prior_units>balance:
            raise PermissionError('Projected units exceed authorization or balance')
        self.check()

    def check(self):
        # Stop before the next reservation with margin for its output, storage and disconnect.
        if time.time()+240>=self.deadline:
            raise PermissionError('Budget reserve reached. Disconnect runtime.')

    def record(self,result):
        result.update(reference_units=self.rate*result['seconds']/3600,units_per_hour=self.rate,
            elapsed_units_estimate=self.prior+self.rate*(time.time()-self.start)/3600)
        return result
