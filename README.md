TestNG P2
===

[![CI](https://github.com/testng-team/testng-p2/actions/workflows/ci.yml/badge.svg)](https://github.com/testng-team/testng-p2/actions/workflows/ci.yml)

The project to generate P2 repo for OSGified TestNG.

The bundles require **Java 11+** at runtime.

The P2 update site is available at: https://testng.org/testng-p2-update-site
Please raise bug or discussion [here](https://github.com/testng-team/testng-p2/issues).
The raw files of P2 update site is available at https://github.com/testng-team/testng-p2-update-site

## Known issue

`net.bytebuddy.byte-buddy.source_1.18.3.jar` is corrupt in the 7.13.0 sites `r202612240143` and `r202612240149`.
Installations from those sites keep the cached copy after updating, because its version is unchanged.
Only the Byte Buddy sources are affected.

To replace the copy, uninstall the TestNG P2 Feature, restart Eclipse, then install it again from the update site.

## Contributors

* Nick Tan <missedone@gmail.com>
* Martin Schreiber <martin@mschreiber.at>
