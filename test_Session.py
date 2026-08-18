import unittest
import tempfile
import os
from PIL import Image
from AscImg import AscImg
from Session import Session

class TestSession(unittest.TestCase):
    """Tests the Session class"""

    def setUp(self):
        """Runs automatically for each test case. It creates a temporary directory that exists
        only for the duration of the test. It builds a path inside the temporary folder
         and creates a 20x10 pixel gray image in memory providing each test a real
         image to run."""
        self.tmpdir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmpdir.name, "test.png")
        Image.new("RGB", (20, 10), (128, 128, 128)).save(self.path)


    def tearDown(self):
        """Runs automatically for each test case. It deletes the temporary directory"""
        self.tmpdir.cleanup()

    def loaded_image(self, alias=None):
        """This is just a helper function that helps create and load an AscImg pointed at the test
        image, so tests don't repeat these lines every time. Since 'test' prefix is not used
        the unittest module will not run it"""

        image = AscImg(self.path, alias)
        image.load()
        return image

    def test_add_image_becomes_current(self):
        """We check that adding an image makes it the current image."""
        session = Session()
        session.add_image(self.loaded_image("a"))
        self.assertEqual(session.current_img, "a")

    def test_adding_image_updates_current(self):
        """We check that adding a new image switches current_img
        to the newly added image"""
        session = Session()
        session.add_image(self.loaded_image("a"))
        session.add_image(self.loaded_image("b"))
        self.assertEqual(session.current_img, "b")

    def test_get_image_by_alias(self):
        """We check that get_image finds an image using its alias."""
        session = Session()
        image = self.loaded_image("a")
        session.add_image(image)
        self.assertIs(session.get_image("a"), image)

    def test_get_image_by_filename(self):
        """We check that get_image also finds an image using its
        filename, even when it was loaded under a different alias."""
        session = Session()
        image = self.loaded_image("cool_alias")
        session.add_image(image)
        self.assertIs(session.get_image(self.path), image)

    def test_get_image_by_current_keyword(self):
        """We check that get_image("current") returns whichever image
        is currently active, matching get_current_image()."""
        session = Session()
        session.add_image(self.loaded_image("a"))
        session.add_image(self.loaded_image("b"))
        self.assertEqual(session.get_image("current").alias, "b")

    def test_unknown_image(self):
        """We check that looking up an alias/filename that was never
        added raises KeyError instead of crashing unexpectedly."""
        session = Session()
        with self.assertRaises(KeyError):
            session.get_image("nope")

    def test_get_current_image(self):
        """Check that the current image can be retrieved."""
        image = self.loaded_image("test")
        session = Session()
        session.add_image(image)
        current = session.get_current_image()
        self.assertIs(current, image)

    def test_get_current_image_without_image(self):
        """Check that getting the current image without loaded images fails."""
        session = Session()
        with self.assertRaises(ValueError):
            session.get_current_image()

    def test_filename_changes_current(self):
        """Check that referencing an image by filename makes it the current image. First I created
        two image paths and created a grayscale image for each. Next I loaded and added them to the session.
        Then I looked up image1 using path1. Looking up an image should make it the current image, thus
        we check that towards the end the current image is image1"""
        path1 = os.path.join(self.tmpdir.name, "first.png")
        path2 = os.path.join(self.tmpdir.name, "second.png")

        Image.new("RGB", (20, 10), (128, 128, 128)).save(path1)
        Image.new("RGB", (20, 10), (128, 128, 128)).save(path2)

        image1 = AscImg(path1, "first")
        image1.load()

        image2 = AscImg(path2, "second")
        image2.load()

        session = Session()

        session.add_image(image1)
        session.add_image(image2)
        session.get_image(path1)

        self.assertEqual(session.current_img, "first")

    def test_session_save_load(self):
        """Check that saving and then loading a session preserves image settings. First we load an image
        and alter its attributes. Next we save it and then reload it. We check if the values of the
        image attributes stayed same."""
        image = AscImg(self.path, "test")
        image.load()
        image.set_width(80)
        image.set_brightness(1.5)
        image.set_contrast(1.8)

        session = Session()
        session.add_image(image)

        session_file = os.path.join(self.tmpdir.name, "session.json")
        session.save(session_file)

        loaded_session = Session.load(session_file)
        loaded_image = loaded_session.get_image("test")

        self.assertEqual(loaded_image.filename, image.filename)
        self.assertEqual(loaded_image.alias, "test")
        self.assertEqual(loaded_image.width, 80)
        self.assertEqual(loaded_image.height, image.height)
        self.assertEqual(loaded_image.brightness, 1.5)
        self.assertEqual(loaded_image.contrast, 1.8)
        self.assertEqual(loaded_session.current_img, "test")



