from AscImg import AscImg
from Session import Session
import os
import json

class CommandLine:
    """This class accepts user commands and sends them to the appropriate
        Session/AscImg operations. It owns the active Session for the
        running program."""

    def __init__(self, session=None):
        """Here we initialise the attributes of the CommandLine class.
         It only has the session attribute. We add a session parameter
         which is set to None if no session parameter is provided."""

        self.session = session if session is not None else Session()

    def load_image(self, user_input):
        """In this function, we accept a user input and using index
        slicing to ensure a  correct input is received, then decode the user-input.
        Otherwise, a user-friendly message is printed.extract filename and alias.
        By default, the filename is used as the image alias, however, if the user
        provides the optional as keyword followed by an alias, the specified alias
        is used instead. Next I created an AscImg object using the filename and
        alias and load it using the load() method. I then added the loaded image
        to the current session and set the alias as the current image.
        For error handling I used try-except to catch file related problems
        like FileNotFound and OSError to ensure the program doesn’t crash."""

        if len(user_input) < 3:
            print("Usage: load image <filename> [as <alias>]")
            return

        try:
            filename = user_input[2]
            alias = filename
            if (len(user_input) >= 5 and user_input[3] == "as"):

                alias = user_input[4]
            image = AscImg(filename, alias)
            image.load()
            self.session.add_image(image)
            print(f"Image loaded: {alias}")
        except (FileNotFoundError, OSError) as error:
            print(f"Could not load image: {error}")

    def info(self):
        """This function prints a summary of every loaded image. 'self.session.images'
        is a dictionary, if its empty we return, otherwise we iterate through the images
        using a for loop and print information about each image's attributes"""

        if not self.session.images:
            print("No images loaded.")
            return
        print("Images:")
        for alias, image in self.session.images.items():
            print(alias)
            print("filename:", image.filename)
            print("size:", (image.original_width, image.original_height))
            print("target size:", (image.width, image.height))
            print("brightness:", image.brightness)
            print("contrast:", image.contrast)
            print()
        print("Current image:", self.session.current_img)

    def set_image_property(self, user_input):
        """In this function we accept the 'user-input' and use index slicing to ensure a
        correct input is received, then decode the user-input. Otherwise, a user-friendly
        message is printed.

        Upon receiving a valid input, using If-else statements we call the appropriate
        function with appropriate input parameters to alter the requested property.
        For error handling I used try-except to prevent the program from crashing due
        to KeyError and ValueError. I also ensured that if the data type is correct, yet
        the user enters an invalid command, we notify the user with an error message."""

        if len(user_input) != 4:
            print("Usage: set <image> <width|height|brightness|contrast> <value>")
            return

        try:
            image_name = user_input[1]
            setting = user_input[2]
            value = user_input[3]
            image = self.session.get_image(image_name)

            if setting == "width":
                image.set_width(int(value))
            elif setting == "height":
                image.set_height(int(value))
            elif setting == "brightness":
                image.set_brightness(float(value))
            elif setting == "contrast":
                image.set_contrast(float(value))
            else:
                print("Unknown setting:", setting)
                return
            print(f"{setting} updated for {image_name}.")
        except KeyError as error:
            print(str(error.args[0]))
        except ValueError as error:
            print("Invalid value:", error)

    def save_session(self, user_input):
        """This function is responsible for saving the given session.
         In this function, we accept a user input and using index slicing
        to ensure a valid input is received, then we extract the filename
        and call session.save(filename) to save the session.
        For error handing I used try-except to ensure the program
        doesn’t crash due to potential OSError."""

        if len(user_input) != 4 or user_input[2] != "as":
            print("Usage: save session as <filename>")
            return

        try:
            filename = user_input[3]
            self.session.save(filename)
            print(f"Session saved to {filename}")
        except OSError as error:
            print(f"Could not save session: {error}")

    def load_session(self, user_input):
        """This function is resposnible for loading a previously
        saved session. Firstly, I used index slicing to decode the
        user input and ensure a valid input is received. In this function,
        I again used try-except for error handling and print user-friendly
        messages to help the user identify errors. If no errors are raised
        we extract the filename from the user input and call
        session = Session.load(filename) to load the session"""

        if len(user_input) != 3:
            print("Usage: load session <filename>")
            return None

        try:
            filename = user_input[2]
            self.session = Session.load(filename)
            print(
                f"Session loaded from {filename}" )
            return self.session
        except FileNotFoundError:
            print(f"Session file '{filename}' ""was not found.")
        except (
                json.JSONDecodeError, KeyError, OSError) as error:
            print(f"Could not load session: {error}")
        return None

    def render_command(self, user_input):
        """This function is responsible for rendering the given image.
        We accept a user input and using index slicing and if-else
        statements call the appropriate function. If input is of
        length 1 then the user entered 'render' only, in this case
        the current image is printed in ASCII art. If length is 2,
        the user entered the name of the file to be rendered, thus
        we find that image and print in ASCII art. Moreover, if user
        entered something like 'render <filename_or_alias> to
         <output_filename>' then we render the given image and save
         it in a newly created file. For error handling I used
         try-except to ensure the program doesn't crash due to
         ValueError,KeyError and OSError. Furthermore, appropriate
         error messages are printed incase an invalid command is
         entered by the user."""

        try:
            if len(user_input) == 1:
                image = self.session.get_current_image()
                print(image.render())

            elif len(user_input) == 2:
                image = self.session.get_image(user_input[1])
                print(image.render())

            elif len(user_input) == 4 and user_input[2] == "to":
                image = self.session.get_image(user_input[1])
                ascii_art = image.render()
                output_file = user_input[3]
                with open(output_file, "w") as file:
                    file.write(ascii_art)
                print(f"ASCII art saved to: {os.path.abspath(output_file)}")
            else:
                print("Invalid render command.")

        except ValueError as error:
            print(error)
        except KeyError as error:
            print(error.args[0])
        except OSError as error:
            print(f"Could not save file: {error}")