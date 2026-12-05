def apply_keras_patches():
    try:
        import keras.src.initializers.random_initializers as ri
        orig_g = ri.GlorotUniform.__init__
        def new_g(self, seed=None, **kw):
            kw.pop('input_axes', None); kw.pop('output_axes', None)
            return orig_g(self, seed=seed, **kw)
        ri.GlorotUniform.__init__ = new_g
    except Exception:
        pass
    try:
        import keras.src.layers.normalization.batch_normalization as bn
        orig_b = bn.BatchNormalization.__init__
        def new_b(self, *args, **kw):
            for k in ('renorm','renorm_clipping','renorm_momentum'):
                kw.pop(k, None)
            return orig_b(self, *args, **kw)
        bn.BatchNormalization.__init__ = new_b
    except Exception:
        pass
    try:
        import keras.src.layers.dense as dense
        orig_d = dense.Dense.__init__
        def new_d(self, *args, **kw):
            kw.pop('quantization_config', None)
            return orig_d(self, *args, **kw)
        dense.Dense.__init__ = new_d
    except Exception:
        try:
            import keras.src.layers.core.dense as dense
            orig_d = dense.Dense.__init__
            def new_d(self, *args, **kw):
                kw.pop('quantization_config', None)
                return orig_d(self, *args, **kw)
            dense.Dense.__init__ = new_d
        except Exception:
            pass
    try:
        import keras.src.layers.convolutional.conv2d as c2d
        orig_c = c2d.Conv2D.__init__
        def new_c(self, *args, **kw):
            kw.pop('quantization_config', None)
            return orig_c(self, *args, **kw)
        c2d.Conv2D.__init__ = new_c
    except Exception:
        pass

apply_keras_patches()
