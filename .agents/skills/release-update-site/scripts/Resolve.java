import java.io.File;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Map;
import java.util.ServiceLoader;
import org.osgi.framework.Bundle;
import org.osgi.framework.BundleException;
import org.osgi.framework.launch.Framework;
import org.osgi.framework.launch.FrameworkFactory;
import org.osgi.framework.wiring.FrameworkWiring;

/** Resolves an Eclipse plugins directory in Equinox; fails if a bundle of the site does not resolve. */
public class Resolve {
  public static void main(String[] args) throws Exception {
    File plugins = new File(args[0]);
    Framework framework =
        ServiceLoader.load(FrameworkFactory.class).iterator().next()
            .newFramework(Map.of("org.osgi.framework.storage", args[1]));
    framework.start();

    var installed = new HashMap<String, Bundle>();
    var errors = new HashMap<String, String>();
    for (File file : plugins.listFiles()) {
      boolean bundle = file.getName().endsWith(".jar") || new File(file, "META-INF").isDirectory();
      if (!bundle || file.getName().startsWith("org.eclipse.osgi_")) continue;
      try {
        installed.put(file.getName(), framework.getBundleContext().installBundle("reference:" + file.toURI()));
      } catch (BundleException e) {
        errors.put(file.getName(), e.getMessage());
      }
    }
    framework.adapt(FrameworkWiring.class).resolveBundles(new ArrayList<>(installed.values()));

    int failed = 0;
    String[] site = new File(args[2]).list();
    for (String name : site) {
      Bundle bundle = installed.get(name);
      if (bundle != null && (bundle.getState() & Bundle.INSTALLED) == 0) continue;
      failed++;
      String reason = errors.getOrDefault(name, "not installed");
      if (bundle != null) {
        try {
          bundle.start(); // the exception names the unsatisfied requirement
        } catch (BundleException e) {
          reason = e.getMessage();
        }
      }
      System.out.println("FAILED " + name + ": " + reason);
    }
    System.out.println("resolved " + (site.length - failed) + "/" + site.length + " site bundles");
    framework.stop();
    framework.waitForStop(10_000);
    System.exit(failed == 0 ? 0 : 1);
  }
}
