Development
===

## Build and release

Building requires JDK 21.

### Bundle versions

p2 caches artifacts by ID and version, so an installed bundle never changes under the same version.
When a build change (Gradle, bnd-platform, bnd instructions) alters a wrapped bundle of an already released
TestNG version, bump `defaultQualifier` in `build.gradle`. Bundles that already ship OSGi metadata get no qualifier.
A bump cannot replace them in existing installs; users must reinstall the feature (see "Known issue" in `README.md`).

### Build beta

```bash
./gradlew updateSiteZip --stacktrace
```

### Build release

```bash
./gradlew clean updateSiteZip -DBUILD_MODE=release
```
