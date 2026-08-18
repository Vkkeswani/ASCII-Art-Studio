from AscImg import AscImg
import json


class Session:
    """This class stores all loaded images and keeps track of the current image."""

    def __init__(self):
        """Here we initialise the attributes of the Session class.
        It conatins an dictionary of loaded images and the current image
        is currently set to None since no images are loaded yet."""
        self.images = {}
        self.current_img = None

    def add_image(self, image):
        """This function simply adds an image to this session and makes it the current
        image"""
        self.images[image.alias] = image
        self.current_img = image.alias

    def get_image(self, alias):
        """Looks up an image by the given alias, filename or by the keyword 'current'.
        This matches the assignment’s requirement that render/set commands may
        refer to an image by alias, filename, or 'current'. Furthermore,
        its worth noting that this lookup updates the current image to
        whichever image was just found. The function raises KeyError if
         none match or a ValueError if 'current' is requested while
         no image has been loaded yet."""

        if alias == "current":
            if self.current_img is None:
                raise ValueError("There is no current image.")
            return self.images[self.current_img]

        if alias in self.images:
            image = self.images[alias]
            self.current_img = alias
            return image

        for image_alias, image in self.images.items():
            if image.filename == alias:
                self.current_img = image_alias
                return image

        raise KeyError(f"Image '{alias}' does not exist.")


    def get_current_image(self):
        """Returns the current image, raising a ValueError with a user-friendly message if
        no image has been loaded yet."""
        if self.current_img is None:
            raise ValueError("There is no current image.")

        return self.get_image(self.current_img)

    def save(self, filename):
        """This function builds a dictionary current_img and a list comprehension
        [image.to_dict() for image in self.images.values()] calling each
        image’s own to_dict(). Then json.dump(data, file, indent=4) is used to
        write it as a readable JSON file."""
        data = {
            "current_img": self.current_img,
            "images": [image.to_dict() for image in self.images.values()],
        }
        with open(filename, "w") as file:
            json.dump(data, file, indent=4)

    @classmethod
    def load(cls, filename):
        """This function opens the given file and parses it into the variable 'data'. It then
        creates a fresh session. For each image dict it re-reads the image file from
        the disk and adds it to the new session using the add_image() function. Lastly,
        we set session.current_img = data["current_img"], this is important since
        the add_image() keeps changing the current image to the image that was last
        added. This would be wrong if the saved current image wasn’t the last one in
        the list. Moreover, it is a @classmethod since it’s constructing a new session
        object rather than acting on an existing one."""

        with open(filename) as file:
            data = json.load(file)
        session = cls()
        for image_data in data["images"]:
            session.add_image(AscImg.from_dict(image_data))
        session.current_img = data["current_img"]
        return session

