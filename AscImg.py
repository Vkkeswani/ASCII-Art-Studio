from PIL import Image, ImageEnhance


class AscImg:
    """ class AscImg stores the features an Ascii Image must have. This includes
     - filename
     - alias (if one exists)
     - original image
     - width
     - height
     - brightness
     - contrast

    The assignment required the height be adjusted based on the image width,
    thus it is initially equaled to None."""

    # It's worth noting that the font characters are taller than they are wide, so I looked
    # up and the consensus on the internet was to we shrink the height by a factor within
    # the range 0.5-0.7 to keep the ASCII art proportional.
    HEIGHT_ASPECT_RATIO = 0.6

    #I used this particular set of ASCII characters to act as pixels in the ASCII art
    #based on the brightness of the original pixel. Different people may user slightly
    # different sets, this set was influence by the examples provided with the assignment
    #instructions.
    ASCII_CHARS = "#@%XhOoxji:. "

    def __init__(self, filename, alias=None):
        """Here we initialise the attributes for the AscImg class which include:
     - filename
     - alias (if one exists)
     - original image
     - width
     - height
     - brightness
     - contrast"""

        self.filename = filename
        self.alias = alias
        self.img = None

        self.width = 50
        self.height = None
        self.brightness = 1
        self.contrast = 1

        self.original_width = None
        self.original_height = None

    def load(self):
        """This function is responsible for Loading the given image and calculate its
        initial dimensions. The respective height value is calculated for width 50 respecting
        the aspect ratio."""

        with Image.open(self.filename) as img:
            self.img = img.copy()
        self.original_width, self.original_height = self.img.size
        self.width = 50
        scale = self.width / self.original_width
        self.height = round(self.original_height * scale * self.HEIGHT_ASPECT_RATIO)

    def set_width(self, new_width):
        """This function is responsible for setting the width of the given image while
        maintaining the aspect ratio for a given height"""

        if new_width <= 0:
            raise ValueError("Width must be greater than zero.")

        scale = new_width / self.original_width
        new_height = round(self.original_height * scale * self.HEIGHT_ASPECT_RATIO)

        if new_height <= 0:
            raise ValueError(
                f"Width {new_width} is too small, the resulting height rounds down to zero.")

        self.width = new_width
        self.height = new_height

    def set_height(self, new_height):
        """This function is responsible for setting the height of the given image while
        maintaining the aspect ratio for a given width"""
        if new_height <= 0:
            raise ValueError("Height must be greater than zero.")

        scale = new_height / (self.original_height * self.HEIGHT_ASPECT_RATIO)
        new_width = round(self.original_width * scale)

        if new_width <= 0:
            raise ValueError(
                f"Height {new_height} is too small, the resulting width rounds down to zero.")

        self.height = new_height
        self.width = new_width

    def set_brightness(self, value):
        """This function is responsible for setting the brightness of the given image """
        if value < 0:
            raise ValueError("Brightness must not be negative.")

        self.brightness = value

    def set_contrast(self, value):
        """This function is responsible for setting the contrast of the given image ."""
        if value < 0:
            raise ValueError("Contrast must not be negative.")

        self.contrast = value

    def render(self):
        """This function is responsible for printing the ASCII version of the image. First
        of all the function checks if there is a loaded image in the session. If there is
        None, a ValueError is raised along with an appropriate error message. Next,
        we create a copy of the image and brightness, contrast and dimensions to the
        updated values if the users altered it otherwise default values are used. The
        command img.convert("L") sets each pixel to an RGB value from 0-255. Lastly we
        iterate over each pixel using a for loop and calculate an index for each pixel
        using index = pixel * n_chars // 255, and then replace that pixel with the
        character on that particular index in the ASCII_CHARS = "#@%XhOoxji:. ".
        After converting each pixel we append it to each line and then append all
         lines to form the art image."""

        if self.img is None:
            raise ValueError("Image has not been loaded.")
        img = ImageEnhance.Brightness(self.img).enhance(self.brightness)
        img = ImageEnhance.Contrast(img).enhance(self.contrast)
        gray_img = img.convert("L").resize((self.width, self.height))
        lines = []
        for y in range(self.height):
            line = ""
            for x in range(self.width):
                pixel = gray_img.getpixel((x, y))
                index = (pixel * (len(self.ASCII_CHARS) - 1) // 255)
                line += self.ASCII_CHARS[index]
            lines.append(line)
        return "\n".join(lines)

    def to_dict(self):
        """This function returns a JSON-serializable dictionary of the image’s setting
        information but not the pixel data"""

        return {
            "filename": self.filename,
            "alias": self.alias,
            "width": self.width,
            "height": self.height,
            "brightness": self.brightness,
            "contrast": self.contrast,
        }

    @classmethod
    def from_dict(cls, data):
        """This is the reverse function of the def to_dict(self), given such a dict it
        builds a new AscImg, rereads  and overwrites the freshly-loaded default
        settings with the saved ones. Moreover, it is a '@classmethod' since it’s constructing
        a new object rather than acting on an existing one."""

        image = cls(data["filename"], data["alias"])
        image.load()
        image.width = data["width"]
        image.height = data["height"]
        image.brightness = data["brightness"]
        image.contrast = data["contrast"]
        return image


