import unittest
import tempfile
import os
from PIL import Image
from AscImg import AscImg


class TestAscImg(unittest.TestCase):
    """Tests the AscImg class"""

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

    def test_default_width(self):
        """We check if the default width of the image equals 50 as required."""
        image = AscImg(self.path)
        image.load()
        self.assertEqual(image.width, 50)

    def test_invalid_width(self):
        """We check if the algorithm correctly rejects 0 and negative input values for width."""
        image = AscImg(self.path)
        image.load()
        for width in [0, -1, -10, -100]:
            with self.assertRaises(ValueError):
                image.set_width(width)

    def test_invalid_height(self):
        """We check if the algorithm correctly rejects 0 and negative input values for height."""
        image = AscImg(self.path)
        image.load()
        for height in [0, -1, -10, -100]:
            with self.assertRaises(ValueError):
                image.set_height(height)

    def test_invalid_brightness(self):
        """We check if the algorithm correctly rejects negative values for brightness.
        Note 0 is acceptable in this case, although it makes the image completely black,
        Thus the ASCII art is simply made with the darkest pixel."""
        image = AscImg(self.path)
        image.load()
        for value in [-1, -10, -100]:
            with self.assertRaises(ValueError):
                image.set_brightness(value)

    def test_invalid_contrast(self):
        """We check if the algorithm correctly rejects negative values for contrast.
        Note 0 is acceptable in this case, although it makes the image quite light,
        Thus the ASCII art is simply made with a lighter pixel."""

        image = AscImg(self.path)
        image.load()
        for value in [-1, -10, -100]:
            with self.assertRaises(ValueError):
                image.set_contrast(value)

    def test_brightness_contrast_values(self):
        """We check that valid brightness and contrast values are actually
        saved onto the image, not just accepted without effect."""
        image = AscImg(self.path)
        image.load()
        image.set_brightness(1.5)
        image.set_contrast(0.8)
        self.assertEqual(image.brightness, 1.5)
        self.assertEqual(image.contrast, 0.8)

    def test_width_changes_height(self):
        """We check that changing the width recalculates the height
        using the same aspect ratio as the original image. For any
        resizes the original image is used not the current one."""

        image = AscImg(self.path)
        image.load()
        image.set_width(100)
        scale = 100 / image.original_width
        expected_height = round(image.original_height * scale * AscImg.HEIGHT_ASPECT_RATIO)
        self.assertEqual(image.height, expected_height)

    def test_height_changes_width(self):
        """We check that changing the height recalculates the width
        using the same aspect ratio as the original image. For any
        resizes the original image is used not the current one."""
        image = AscImg(self.path)
        image.load()
        image.set_height(40)
        scale = 40 / (image.original_height * AscImg.HEIGHT_ASPECT_RATIO)
        expected_width = round(image.original_width * scale)
        self.assertEqual(image.width, expected_width)

    def test_render_before_loading(self):
        """We check if the algorithm correctly raises ValueError when
        rendering an image before loading it."""

        image = AscImg(self.path)
        with self.assertRaises(ValueError):
            image.render()

    def test_render_size(self):
        """We check that render() returns a string with exactly
        image.height lines, each exactly image.width characters long."""
        image = AscImg(self.path)
        image.load()
        art = image.render()
        lines = art.split("\n")
        self.assertEqual(len(lines), image.height)
        self.assertTrue(all(len(line) == image.width for line in lines))

    def test_missing_file(self):
        """We check that loading a file that doesn't exist raises
        FileNotFoundError instead of some less helpful error."""
        image = AscImg("this_file_does_not_exist.png")
        with self.assertRaises(FileNotFoundError):
            image.load()

    def test_to_dict_round_trip(self):
        """We check if the algorithm correctly converts the image to a dictionary and back."""
        image = AscImg(self.path, "test")
        image.load()
        image.set_width(30)
        image.set_brightness(1.5)
        image.set_contrast(1.8)

        data = image.to_dict()
        restored = AscImg.from_dict(data)

        self.assertEqual(restored.filename, image.filename)
        self.assertEqual(restored.alias, image.alias)
        self.assertEqual(restored.width, image.width)
        self.assertEqual(restored.height, image.height)
        self.assertEqual(restored.brightness, image.brightness)
        self.assertEqual(restored.contrast, image.contrast)


    def test_corrupted_file(self):
        """In this test we check if the program correctly rejects corrupted files
         or files that are not images and therefore cannot be processed by our algorithm."""

        corrupt_image_path = os.path.join(self.tmpdir.name, "corrupted.jpg")
        with open(corrupt_image_path, "wb") as f:
            f.write(b"not actually an image")

        image = AscImg(corrupt_image_path)
        with self.assertRaises(OSError):
            image.load()

    def test_Aspect_ratio(self):
        """Here we check that the algorithm correctly applies the constant HEIGHT_ASPECT_RATIO
        when loading the image."""
        image = AscImg(self.path)
        image.load()
        scale = image.width / image.original_width
        expected_height = round(
            image.original_height * scale * AscImg.HEIGHT_ASPECT_RATIO)
        self.assertEqual(image.height, expected_height)

    def test_brightness_render(self):
        """Here we check that changing brightness also changes the ASCII rendering. Here we use
        the simple image created during SetUp."""
        image = AscImg(self.path)
        image.load()
        normal = image.render()
        image.set_brightness(2.0)
        brighter = image.render()
        self.assertNotEqual(normal, brighter)

    def test_contrast_render(self):
        """Check that changing contrast also changes the ASCII rendering. Here we do not use
        the simple image created during SetUp, because contrast works differently it makes certain
        darker pixel even darker and lighter pixel even lighter. This if a simple gray image made
        during SetUp is used this change will not be visible. Thus, for this function I custom
        created a horizontal gradient image from dark to light to be able to detect this change."""

        contrast_path = os.path.join(self.tmpdir.name, "contrast.png")
        img = Image.new("RGB", (20, 10))
        for x in range(20):
            value = x * 255 // 19
            for y in range(10):
                img.putpixel((x, y), (value, value, value))

        img.save(contrast_path)
        image = AscImg(contrast_path)
        image.load()
        normal = image.render()
        image.set_contrast(2.0)
        higher_contrast = image.render()
        self.assertNotEqual(normal, higher_contrast)

    def test_width_too_small(self):
        """This function is responsible for testing set_width() functions
         accepting a height that results in a nearly zero value for height
         raises a ValueError"""

        image = AscImg(self.path)
        image.load()
        with self.assertRaises(ValueError):
            image.set_width(1)

    def test_height_too_small(self):
        """This function is responsible for testing set_height() functions
         accepting a width that results in a nearly zero value for width
         raises a ValueError. Compared to the 'test_width_too_small()'
         function the case is slightly different due to ASPECT_RATIO.
         Even using width of 1 gives a height value greater than 1.
         Thus, for this test I created a new test where this particular
         case can be observed."""

        tall_image_path = os.path.join(self.tmpdir.name, "tall.png")
        Image.new("RGB", (5, 100), (128, 128, 128)).save(tall_image_path)

        image = AscImg(tall_image_path)
        image.load()
        with self.assertRaises(ValueError):
            image.set_height(1)





