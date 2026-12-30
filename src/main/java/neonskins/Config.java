package neonskins;

import com.google.gson.Gson;
import java.nio.file.Files;
import java.nio.file.Path;
import net.fabricmc.loader.api.FabricLoader;

/** Выбранные варианты, -1 означает обычный вид. */
public class Config {
    private static final Path FILE = FabricLoader.getInstance().getConfigDir().resolve("neonskins.json");
    public static Config current = load();

    public int sword = -1;
    public int armor = -1;
    public int pearl = -1;
    public int totem = -1;
    public int mace = -1;
    public int res = 16;

    private static Config load() {
        try {
            Config config = new Gson().fromJson(Files.readString(FILE), Config.class);
            if (config != null) return config;
        } catch (Exception ignored) {
        }
        return new Config();
    }

    public static void save() {
        try {
            Files.writeString(FILE, new Gson().toJson(current));
        } catch (Exception e) {
            e.printStackTrace();
        }
    }
}
