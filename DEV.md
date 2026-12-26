Development
===

## Build and release

Building requires JDK 21.

### Build beta

```bash
./gradlew updateSiteZip --stacktrace
```

### Build release

```bash
./gradlew clean updateSiteZip -DBUILD_MODE=release
```
