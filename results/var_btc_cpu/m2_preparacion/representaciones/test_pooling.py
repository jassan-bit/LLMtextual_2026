import unittest
import numpy as np
from pooling import pool

class TestPool(unittest.TestCase):
    def setUp(self):
        self.x = np.array([[[3,0],[0,4],[99,99]]])
    def test_end(self):
        np.testing.assert_allclose(pool(self.x,[[1,1,0]])[0], [[0,1]])
    def test_mean(self):
        np.testing.assert_allclose(pool(self.x,[[1,1,0]])[1], [[0.6,0.8]])
    def test_left(self):
        np.testing.assert_allclose(pool(np.roll(self.x,1,axis=1),[[0,1,1]]),pool(self.x,[[1,1,0]]))
    def test_empty(self):
        with self.assertRaises(ValueError): pool(self.x,[[0,0,0]])
    def test_badmask(self):
        with self.assertRaises(ValueError): pool(self.x,[[1,2,0]])
    def test_shape(self):
        with self.assertRaises(ValueError): pool(self.x,[[1,1]])
    def test_nan(self):
        with self.assertRaises(ValueError): pool(self.x*np.nan,[[1,1,0]])
    def test_zero(self):
        with self.assertRaises(ValueError): pool(self.x*0,[[1,1,0]])
    def test_mixed(self):
        x=np.repeat(self.x,2,axis=0)
        np.testing.assert_allclose(pool(x,[[1,0,0],[1,1,0]])[0],[[1,0],[0,1]])
