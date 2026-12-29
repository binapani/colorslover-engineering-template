# Unity guide

Tests are in the [QA module](QA.md).

**Build**
- The Unity version is fixed in `ProjectVersion.txt`. Commit `Assets`, `Packages` and `ProjectSettings` with their
  `.meta` files, and never `Library`, `Temp` or builds.
- Large images and sounds use Git LFS. Decide this before the first one is committed.
- Rules of the game are plain C# classes without scenes, so that they can be tested quickly.
- With the Editor closed, tests run from the command line, for `EditMode` and `PlayMode`:

```text
Unity -batchmode -projectPath . -runTests -testPlatform EditMode -testResults results.xml
```

- Building Unity on GitHub needs a Unity license as a secret, so there is no ready workflow here. Until the product has
  one, write in `ci_exception` of `product/PRODUCT.yaml` how it is tested.
- Release from a clean build. Leftovers of an earlier build can put old settings into an app.

**Security**
- Keystore and passwords stay outside the project and out of logs, with a tested backup.
- Saved games and scores on the device can be changed by the player. Check purchases and rankings on a server.
- Ask only for permissions the game needs. Check what each plugin collects.

**Release**
- Application ID and upload key never change. The version code rises with every upload.
- Try the final build on a real device, including an update over the previous version with saved progress.
- Check the current store rules, the privacy information and the rules for children. Release in stages.
