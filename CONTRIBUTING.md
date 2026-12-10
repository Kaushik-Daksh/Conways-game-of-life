# Contributing to Conway's Game of Life

Thank you for your interest in contributing to this project!

Contributions, suggestions, bug reports, and improvements are welcome. Whether you're fixing a bug, improving performance, or adding a new feature, your help is appreciated.

## Getting Started

Before making changes, make sure you have:

- Python 3 installed.
- Git installed.
- Pygame installed.

### 1. Fork the Repository

Fork this repository to your own GitHub account.

### 2. Clone Your Fork

```bash
git clone https://github.com/YOUR-USERNAME/Conways-game-of-life.git
cd Conways-game-of-life
```

### 3. Install Dependencies

This installs Pygame (to run the game) and pytest (to run the tests):

```bash
python -m pip install -r requirements-dev.txt
```

### 4. Run the Project

```bash
python conway.py
```

Make sure the simulation launches and works before making changes.

## Making Changes

1. Create a new branch for your changes:

   ```bash
   git checkout -b feature/your-feature-name
   ```

2. Make your changes while keeping the existing functionality intact.

3. Test your changes by running the application:

   ```bash
   python conway.py
   ```

4. Commit your changes with a clear and descriptive message:

   ```bash
   git add .
   git commit -m "Add your change description"
   ```

5. Push your branch:

   ```bash
   git push origin feature/your-feature-name
   ```

6. Open a Pull Request against the original repository's `main` branch.

## Contribution Guidelines

Please keep the following points in mind:

- Write clean, readable, and maintainable Python code.
- Follow consistent naming conventions and indentation.
- Keep changes focused on the issue or feature being addressed.
- Avoid introducing unnecessary dependencies.
- Ensure existing simulation functionality continues to work.
- Provide a clear explanation of your changes in your Pull Request.
- Include screenshots or recordings when they help demonstrate visual changes.

## Reporting Bugs

If you find a bug, please open a GitHub Issue and include:

- A clear description of the problem.
- Steps to reproduce the issue.
- Expected behaviour and actual behaviour.
- Relevant screenshots or error messages, if available.

## Suggesting Features

Feature suggestions are welcome!

Open a GitHub Issue describing:

- The feature you would like to see.
- Why it would be useful.
- How you think it could improve the project.

## Questions and Discussions

If you have questions or ideas, feel free to open an issue for discussion.

Thank you for helping improve Conway's Game of Life!

Happy coding! 🚀