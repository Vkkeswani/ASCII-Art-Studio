import unittest
import tempfile
import os
import io
from PIL import Image
from AscImg import AscImg
from Command_Line import CommandLine

from unittest.mock import patch


class TestCommandLine(unittest.TestCase):
    """Tests the CommandLine class"""

    def setUp(self):
        """Runs automatically for each test case. It creates a temporary directory that exists
        only for the duration of the test. It builds a path inside the temporary folder
         and creates a 20x10 pixel gray image in memory providing each test a real
         image to run."""

        self.tmpdir = tempfile.TemporaryDirectory()
        self.image_path = os.path.join(self.tmpdir.name, "test.png")
        Image.new("RGB", (20, 10), (128, 128, 128)).save(self.image_path)
        self.cl = CommandLine()

    def tearDown(self):
        """Runs automatically for each test case. It deletes the temporary directory"""
        self.tmpdir.cleanup()

    def loaded_cl_with_image(self, alias="pic"):
        """This is not a test, just a helper function used frequently in the following tests."""
        image = AscImg(self.image_path, alias)
        image.load()
        self.cl.session.add_image(image)
        return image


    def test_render_to_file_writes_matching_ascii_art(self):
        """We load an image using the helper function, and builds an Ascii version of it.
        It then compares it against calling image.render() directly. Thereby, testing that
        identical output is produced."""

        image = self.loaded_cl_with_image()

        output_path = os.path.join(self.tmpdir.name, "output.txt")
        user_input = ["render", "pic", "to", output_path]

        self.cl.render_command(user_input)

        with open(output_path) as f:
            saved_art = f.read()

        self.assertEqual(saved_art, image.render())


    def test_render_to_console(self):
        """Loads the image, and uses the mock (patch("sys.stdout", new=io.StringIO()) for the duration
        of the 'with' block anything the code tries to print is redirected to an in memory string buffer.
        Next it calls the render command and reads back everything printed using output.getvalue() and
        compares it to image.render().)"""

        image = self.loaded_cl_with_image()
        with patch("sys.stdout", new=io.StringIO()) as output:
            self.cl.render_command(["render", "pic"])

        self.assertEqual(output.getvalue().strip(), image.render())

    def test_render_current_image(self):
        """Loads the image, and uses the mock (patch("sys.stdout", new=io.StringIO()) for the duration
        of the 'with' block anything the code tries to print is redirected to an in memory string buffer.
        Next it calls the render command and reads back everything printed using output.getvalue() and
        compares it to image.render() however without any arguments thus it should by default render the
        current image.)"""

        image = self.loaded_cl_with_image()

        with patch("sys.stdout", new=io.StringIO()) as output:
            self.cl.render_command(["render"])

        self.assertEqual(output.getvalue().strip(), image.render())

    def test_load_image_with_alias(self):
        """Loads the image, and calls 'self.cl.load_image(["load", "image", self.image_path, "as", "pic"])'
        proving that the alias ('pic' in this case) was correctly parsed. It ensures the filename itself
        is not used as the dictionary key confirming that the code didn't fall back to its default
        behaviour of using filenames when no alias is given."""

        self.cl.load_image(["load", "image", self.image_path, "as", "pic"])

        self.assertIn("pic", self.cl.session.images)
        self.assertNotIn(self.image_path, self.cl.session.images)

    def test_load_image_missing_file(self):
        """Loads the image and captures tried to load nope.png which does not exist. The test checks
         that the appropriate error is found and message is printed. The test checks thata failed
         load doesn't leave a broken entry in the session."""

        with patch("sys.stdout", new=io.StringIO()) as output:
            self.cl.load_image(["load", "image", "nope.png"])

        self.assertIn("Could not load image", output.getvalue())
        self.assertEqual(self.cl.session.images, {})

    def test_set_width(self):
        """Loads the image, and sets the width of the image to a given integer. Next it checks
        the string saved is correct. This test only checks that the command layer dispatches correctly"""
        self.loaded_cl_with_image()
        self.cl.set_image_property(["set", "pic", "width", "80"])

        self.assertEqual(self.cl.session.get_image("pic").width, 80)

    def test_set_unknown_setting(self):
        """Loads an image and sends a command with an invalid setting name. It confirms
        that the error is correctly handled by the algorithm. """
        self.loaded_cl_with_image()

        with patch("sys.stdout", new=io.StringIO()) as output:
            self.cl.set_image_property(["set", "pic", "sharpness", "1"])

        self.assertIn("Unknown setting", output.getvalue())

    def test_set_unknown_image(self):
        """Loads an image and sends a set command referencing an image alias
        'nope' that was never loaded.  It checks that an appropriate error is raised """

        with patch("sys.stdout", new=io.StringIO()) as output:
            self.cl.set_image_property(["set", "nope", "width", "80"])

        message = output.getvalue()
        self.assertIn("does not exist", message)
        self.assertNotIn('"', message)

    def test_save_and_load_session_round_trip(self):
        """Loads and image into self.cl session. It calls the save command which
        saves a JSON file to session_path. Next it simulates a fresh program start and
        reads the saves JSON file rebuilding a session. Confirms that the given image
        is present in the new session proving the save/load round trip"""
        self.loaded_cl_with_image()
        session_path = os.path.join(self.tmpdir.name, "s1.json")

        self.cl.save_session(["save", "session", "as", session_path])

        new_cl = CommandLine()
        new_cl.load_session(["load", "session", session_path])

        self.assertIn("pic", new_cl.session.images)

    def test_load_session_missing_file(self):
        """It saves a reference to the 'self.cl.session' before the failed load to be able to compare
        later. Next it attempts to load a nonexistent file and confirms the appropriate error
        is raised. """
        original_session = self.cl.session

        with patch("sys.stdout", new=io.StringIO()) as output:
            self.cl.load_session(["load", "session", "nope.json"])

        self.assertIn("was not found", output.getvalue())
        self.assertIs(self.cl.session, original_session)


    def test_info_no_images(self):
        """Confirm that appropriate error message is printed when no images are present."""
        with patch("sys.stdout", new=io.StringIO()) as output:
            self.cl.info()

        self.assertIn("No images loaded", output.getvalue())

    def test_info_lists_loaded_image(self):
        """Loads an image using the helper function and checks that both the image and
        property list is printed correctly."""
        self.loaded_cl_with_image()

        with patch("sys.stdout", new=io.StringIO()) as output:
            self.cl.info()

        message = output.getvalue()
        self.assertIn("pic", message)
        self.assertIn("Current image: pic", message)

