# Using eclipse to symbolically debug programs in the emulator

The eclipse plugin allows symbolically debugging programs in the emulator.  It can examine registers and memory, single step, and set breakpoints.

![Eclipse Workspace](https://github.com/jbush001/VectorProc/wiki/eclipse-emulator.png)

There are a few things that are required to set this up.
 - You must have the project explorer visible and have your project selected.
 - Create a new debug configuration manually.  Go to run-> debug configurations.  Select emulator and press the + sign a the top left side of the window.  Select the new item and press 'debug'.  From then on, you can find this in the debug history menu.
