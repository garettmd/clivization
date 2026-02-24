# Instructions for the clivization game development

## Basic dev workflow

If user specifies a specific issue or says to work on something on Linear, follow these practices
    - Use the Linear app (https://linear.app) for tracking development. Work is done in the "CLIvization" project
    - When starting work on an issue, mark it as in progress
    - Always change to planning mode and create a plan for how to resolve the issue before making changes. If it makes sense, come up with some options that the user can choose from. For simple tasks, it might make sense not to consider multiple options. Use your discretion
    - Present the plan as a comment on the ticket
    - After the user makes a choice for implementation, and you have completed it, make a note of what was done as a comment on the Linear issue.
    - Commit the changes, push the branch to Github, and create a PR there
    - Use git worktrees to organize feature work. Utilize the worktrunk (wt) CLI and its accompanying skill to assist, unless you have been started in an existing worktree
    - Prior to starting a new feature, fix, etc. make sure you've pulled the latest code from main and that it's changes are incorporated into your worktree

## Game Vision

We want to make a game that is __similar__ to Civilization 1, but on the CLI. Note that the goal is not to make a __clone__ of Civ, but instead something inspired by it. The mechanics will (probably) be similar as will the feel. The game will be a turn-based, grand strategy game covering millennia of human history. The app should support using the mouse, but make it keyboard-native. This means everything can be accessed via keyboard, and the keyboard should be the easiest, most natural, and most effective way to accomplish anything in the game.

## Philosophy
- Ideals laid out in this doc are __ideals__, not commandments. Break rules when the need dictates

