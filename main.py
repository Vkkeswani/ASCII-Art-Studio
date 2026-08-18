from Command_Line import CommandLine

def main():
    """Starts and runs the ASCII Art Studio. It firstly creates a CommandLine,
        then loops reading and dispatching user commands using if-else statements and
         index slicing until quit. """

    print("Welcome to ASCII Art Studio!")
    cl = CommandLine()

    while True:
        try:
            user_input = input("Enter a command: ").split()
        except EOFError:
            print("Bye!")
            break

        if not user_input:
            continue

        if len(user_input) >= 2 and user_input[0] == "load" and user_input[1] == "image":
            cl.load_image(user_input)
        elif user_input[0] == "info":
            cl.info()
        elif user_input[0] == "render":
            cl.render_command(user_input)
        elif user_input[0] == "set":
            cl.set_image_property(user_input)
        elif user_input[0] == "save" and len(user_input) >= 2 and user_input[1] == "session":
            cl.save_session(user_input)
        elif user_input[0] == "load" and len(user_input) >= 2 and user_input[1] == "session":
            cl.load_session(user_input)
        elif user_input[0] == "quit":
            print("Bye!")
            break
        else:
            print("Unknown command.")

if __name__ == "__main__":
    main()