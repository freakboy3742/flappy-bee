# Flappy Bee

A clone of the game *Flappy Bird*, using PyGame CE, configured for deployment with Briefcase. Briefcase supports deployment to desktop platforms (macOS, Windows, and Linux); mobile platforms (Android and iOS); and the web (Pyodide). This app has been tested on macOS, Android and iOS.

The code is based on Timo Wilken's [flappy-bird-pygame](https://github.com/TimoWilken/flappy-bird-pygame).

## Building the app

Building and running on iOS requires a macOS 26+ machine with Xcode and an iOS SDK installed. Android apps can be built on macOS and Linux. It should be possible to build and run an Android app on Windows as well, but it is *not* currently possible to compile PyGame for Android on Windows. If you obtain the compiled wheels (the contents of the `wheelhouse` folder) from someone with a Linux or macOS machine, you should be able to skip over step 6 and 7, and replace step 8 with copying in the pre-compiled wheels into the `wheelhouse` directory.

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
    python -m pip install briefcase cibuildwheel
    cd flappy-bee
    ```

6. Use an initial initial Briefcase build to trigger an install of the Android and/or iOS SDKs.

    If you're building for Android, and you already have Java and the Android SDK, you can skip this step, and provide the relevant paths in step 7. If you don't, run:
    ```
    briefcase build android
    briefcase build iOS
    rm -rf build
    ```

    To build for iOS, run:
    ```
    briefcase build android
    briefcase build iOS
    rm -rf build
    ```
    This won't install anything itself, but it will verify that you have Xcode and iOS SDKs installed; if you don't, it will prompt you to install them.

    **For both iOS and Android, these builds will fail**. You'll see error messages about being unable to find `pygame-ce` wheels (possibly buried deep in a Gradle error log). The build failure is expected - we haven't built PyGame CE for mobile yet. We're only using Briefcase here because it's an easy way to get an Android SDK, and to verify iOS build requirements.

7. (Android only) Export the location of Java and the Android SDK from the Briefcase cache folder. On macOS, these will be:

    ```console
    export ANDROID_HOME=$HOME/Library/Caches/org.beeware.briefcase/tools/android_sdk
    export JAVA_HOME=$HOME/Library/Caches/org.beeware.briefcase/tools/java17/Contents/Home
    ln -si ./21.0 $ANDROID_HOME/cmdline-tools/latest
    ```

    On Linux:

    ```console
    export ANDROID_HOME=$HOME/.cache/briefcase/tools/android_sdk
    export JAVA_HOME=$HOME/.cache/briefcase/tools/java17
    ln -si ./21.0 $ANDROID_HOME/cmdline-tools/latest

7. Build PyGame CE for mobile platforms.

    For Android:
    ```console
    cd ../pygame-ce
    CIBW_BUILD="cp314-*" cibuildwheel --platform android --archs all
    ```

    For iOS:
    ```console
    cd ../pygame-ce
    CIBW_BUILD="cp314-*" cibuildwheel --platform ios
    ```

8. Link the PyGame CE wheelhouse into the Flappy Bee project:

    ```console
    cd ../flappy-bee
    ln -si ../pygame-ce/wheelhouse
    ```

8. At this point `ls wheelhouse` should contain Android and/or iOS wheels. You can now run Flappy Bee on a device emulator:

    ```console
    briefcase run android
    briefcase run iOS
    ```

    You can also run the game on a physical device. To do this, run:

    ```console
    briefcase run android -d
    briefcase run iOS -d
    ```

    and select a physical device from the list of options. This will require some configuration steps for your device. If you're using an Android device, the menu will walk you through the process of configuring your device. If you're using iOS, you'll need to configure a code signing identity; the [Briefcase documentation](https://briefcase.beeware.org/en/latest/reference/platforms/iOS/xcode/#ios-deploy) provides details.

## Playing the game

You control the little bee. You can make it climb by pressing `↑` (up), `⏎` (return), `␣` (space), or pressing on the window. Don't crash into any pipes! For every pipe you pass without colliding, you get one point.

Although the instructions here are for running on iOS and Android, you can also run the game on Linux, Windows and Android. Running `briefcase run` will generate a standalone desktop application for Flappy Bee; `briefcase package` will create an installer.
