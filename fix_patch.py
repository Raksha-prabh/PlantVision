# patches to apply before loading keras models
import keras.src.initializers.random_initializers as ri
_orig_g = ri.GlorotUniform.__init__
def _new_g(self, seed=None, **kw):
    kw.pop('input_axes', None); kw.pop('output_axes', None)
    return _orig_g(self, seed=seed, **kw)
ri.GlorotUniform.__init__ = _new_g

try:
    import keras.src.layers.normalization.batch_normalization as bn
    _orig_b = bn.BatchNormalization.__init__
    def _new_b(self, *args, **kw):
        for k in ('renorm','renorm_clipping','renorm_momentum'):
            kw.pop(k, None)
        return _orig_b(self, *args, **kw)
    bn.BatchNormalization.__init__ = _new_b
except Exception:
    pass

try:
    import keras.src.layers.core.dense as dense  
    _orig_d = dense.Dense.__init__
    def _new_d(self, *args, **kw):
        kw.pop('quantization_config', None)
        return _orig_d(self, *args, **kw)
    dense.Dense.__init__ = _new_d
except Exception:
    try:
        import keras.src.layers.core.dense as dense
        _orig_d = dense.Dense.__init__
        def _new_d(self, *args, **kw):
            kw.pop('quantization_config', None)
            return _orig_d(self, *args, **kw)
        dense.Dense.__init__ = _new_d
    except Exception:
        pass

try:
    import keras.src.layers.convolutional.conv2d as c2d
    _orig_c = c2d.Conv2D.__init__
    def _new_c(self, *args, **kw):
        kw.pop('quantization_config', None)
        return _orig_c(self, *args, **kw)
    c2d.Conv2D.__init__ = _new_c
except Exception:
    pass
