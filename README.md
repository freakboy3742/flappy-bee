# Flappy Bee

A clone of the game *Flappy Bird*, using PyGame CE, configured for deployment with Briefcase. Briefcase supports deployment to desktop platforms (macOS, Windows, and Linux); mobile platforms (Android and iOS); and the web (Pyodide). This app has been tested on macOS, Android and iOS.

The code is based on Timo Wilken's [flappy-bird-pygame](https://github.com/TimoWilken/flappy-bird-pygame).

## Building the app

1. Create a working directory for mobile PyGame projects:

    ```console
    $ mkdir pygame-mobile
    $ cd pygame-mobile
    ```

2. Clone the Flappy Bee repository:

    ```console
    $ git clone https://github.com/freakboy3742/flappy-bee
    ```

2. Clone the `mobile-support` branch of my PyGame-CE clone.

    ```console
    $ git clone https://github.com/freakboy3742/pygame-ce@mobile-support
    ```

3. Create and activate a virtual environment

    ```console
    $ python3.14 -m venv venv
    $ source venv/bin/activate
    ```

4. Install Briefcase, and perform initial builds of Flappy Bee for iOS and/or Android. These builds will fail, but they will trigger the installation of Java and the Android SDK; and they will confirm that the relevant iOS SDKs are installed.

    ```console
    (venv) $ pip install briefcase
    (venv) $ cd flappy-bee
    (venv) $ briefcase build android
    (venv) $ briefcase build iOS
    ```

5. (Android only) Export the location of Java and the Android SDK from the Briefcase cache folder. On macOS, these will be:

    ```console
    (venv) $ export ANDROID_HOME=$HOME/Library/Caches/org.beeware.briefcase/tools/android_sdk/
    (venv) $ export JAVA_HOME=$HOME/Library/Caches/org.beeware.briefcase/tools/java17/Contents/Home
    ```

    On Linux:

    ```console
    (venv) $ export ANDROID_HOME=$HOME/.cache/briefcase/tools/android_sdk/
    (venv) $ export JAVA_HOME=$HOME/.cache/briefcase/tools/java17
    ```

    On Windows:

    ```doscon
    (venv) C:\...>set ANDROID_HOME=%LOCALAPPDATA%/BeeWare/briefcase/Cache/tools/android_sdk/
    (venv) C:\...>set JAVA_HOME=%LOCALAPPDATA%/BeeWare/briefcase/Cache/tools/java17
    ```


6. Build PyGame CE for mobile platforms:

    ```console
    (venv) $ cd ../pygame-ce
    (venv) $ CIBW_BUILD="cp314-*" cibuildwheel --platform android --archs all
    (venv) $ CIBW_BUILD="cp314-*" cibuildwheel --platform ios
    ```

7. Link the

    ```console
    (venv) $ cd ../flappy-bee
    (venv) $ ln -si ../pygame-ce/wheelhouse
    ```

8. At this point `ls wheelhouse` should should Android and/or iOS wheels. You can now run Flappy Bee:

    ```console
    (venv) $ briefcase run android
    (venv) $ briefcase run iOS
    ```

## Playing the game

You control the little bee. You can make it climb by pressing `↑` (up), `⏎`
(return), `␣` (space), or clicking into the window. Don't crash into any pipes!
For every pipe you pass without colliding, you get one point.
