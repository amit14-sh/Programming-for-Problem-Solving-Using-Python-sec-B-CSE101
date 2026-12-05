import unittest
suite = unittest.defaultTestLoader.discover("tests", top_level_dir=".")
unittest.TextTestRunner(verbosity=2).run(suite)
