import unittest

import test_AscImg
import test_Command_Line
import test_Session


if __name__ == "__main__":
    loader = unittest.TestLoader()

    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromModule(test_AscImg))
    suite.addTests(loader.loadTestsFromModule(test_Command_Line))
    suite.addTests(loader.loadTestsFromModule(test_Session))

    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite)