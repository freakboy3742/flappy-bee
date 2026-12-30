# Flappy Bee

A clone of the game *Flappy Bird*, using PyGame CE, configured for deployment with Briefcase. Briefcase supports deployment to desktop platforms (macOS, Windows, and Linux); mobile platforms (Android and iOS); and the web (Pyodide). This app has been tested on macOS, Android and iOS.

The code is based on Timo Wilken's [flappy-bird-pygame](https://github.com/TimoWilken/flappy-bird-pygame).

## Building the app

1. Create a working directory for mobile PyGame projects:

    ```console
    mkdir pygame-mobile
    cd pygame-mobile
    ```

2. Clone the Flappy Bee repository:

    ```console
    git clone https://github.com/freakboy3742/flappy-bee
    ```

3. Clone the `mobile-support` branch of my PyGame-CE clone.

    ```console
    git clone -b mobile-support https://github.com/freakboy3742/pygame-ce
    ```

4. Create and activate a virtual environment

    ```console
    python3.14 -m venv venv
    source venv/bin/activate
    ```

5. Install Briefcase, and perform initial builds of Flappy Bee for iOS and/or Android. These builds will fail, but they will trigger the installation of Java and the Android SDK; and they will confirm that the relevant iOS SDKs are installed.

    ```console
    pip install briefcase
    cd flappy-bee
    briefcase build android
    briefcase build iOS
    ```

6. (Android only) Export the location of Java and the Android SDK from the Briefcase cache folder. On macOS, these will be:

    ```console
    export ANDROID_HOME=$HOME/Library/Caches/org.beeware.briefcase/tools/android_sdk/
    export JAVA_HOME=$HOME/Library/Caches/org.beeware.briefcase/tools/java17/Contents/Home
    ```

    On Linux:

    ```console
    export ANDROID_HOME=$HOME/.cache/briefcase/tools/android_sdk/
    export JAVA_HOME=$HOME/.cache/briefcase/tools/java17
    ```

    On Windows:

    ```doscon
    (venv) C:\...>set ANDROID_HOME=%LOCALAPPDATA%/BeeWare/briefcase/Cache/tools/android_sdk/
    (venv) C:\...>set JAVA_HOME=%LOCALAPPDATA%/BeeWare/briefcase/Cache/tools/java17
    ```


7. Build PyGame CE for mobile platforms:

    ```console
    cd ../pygame-ce
    CIBW_BUILD="cp314-*" cibuildwheel --platform android --archs all
    CIBW_BUILD="cp314-*" cibuildwheel --platform ios
    ```

8. Link the PyGame CE wheelhouse into the Flappy Bee project:

    ```console
    cd ../flappy-bee
    ln -si ../pygame-ce/wheelhouse
    ```

8. At this point `ls wheelhouse` should should Android and/or iOS wheels. You can now run Flappy Bee:

    ```console
    briefcase run android
    briefcase run iOS
    ```

## Playing the game

You control the little bee. You can make it climb by pressing `↑` (up), `⏎`
(return), `␣` (space), or clicking into the window. Don't crash into any pipes!
For every pipe you pass without colliding, you get one point.
