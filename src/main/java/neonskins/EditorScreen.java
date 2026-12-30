package neonskins;

import java.awt.image.BufferedImage;
import java.nio.file.Files;
import java.nio.file.Path;
import javax.imageio.ImageIO;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.text.Text;

/** Редактор своей текстуры 16x16. */
public class EditorScreen extends Screen {
    private static final int CELL = 10;
    private static final int[] PALETTE = {0xFFFF1F2D, 0xFF8F0024, 0xFF101014, 0xFF5E5E66, 0xFFFFFFFF,
            0xFFFF7A00, 0xFFFFD23F, 0xFF2EE66B, 0xFF2F6BFF, 0xFFB45CFF, 0xFF8A6248, 0x00000000};
    private final String kind;
    private final int[][] pixels = new int[16][16];
    private int color = PALETTE[0];
    private String message = "";

    public EditorScreen(String kind) {
        super(Text.literal("Редактор"));
        this.kind = kind;
        try {
            if (Files.exists(png())) {
                BufferedImage image = ImageIO.read(png().toFile());
                for (int x = 0; x < 16; x++)
                    for (int y = 0; y < 16; y++) pixels[x][y] = image.getRGB(x, y);
            }
        } catch (Exception e) {
            message = "Не удалось открыть старую текстуру";
        }
    }

    private static Path pack() {
        return FabricLoader.getInstance().getGameDir().resolve("resourcepacks").resolve("NeonSkins-MyTextures");
    }

    private Path png() {
        return pack().resolve("assets/neonskins/textures/item/custom_" + kind + ".png");
    }

    private void save() {
        try {
            Files.createDirectories(png().getParent());
            Files.writeString(pack().resolve("pack.mcmeta"),
                    "{\"pack\":{\"pack_format\":46,\"description\":\"My textures\"}}");
            BufferedImage image = new BufferedImage(16, 16, BufferedImage.TYPE_INT_ARGB);
            for (int x = 0; x < 16; x++)
                for (int y = 0; y < 16; y++) image.setRGB(x, y, pixels[x][y]);
            ImageIO.write(image, "png", png().toFile());
            Config c = Config.current;
            switch (kind) {
                case "sword" -> c.sword = 200;
                case "pearl" -> c.pearl = 200;
                case "totem" -> c.totem = 200;
                default -> c.mace = 200;
            }
            Config.save();
            message = "Сохранено! Включите пакет NeonSkins-MyTextures";
            client.reloadResources();
        } catch (Exception e) {
            message = "Ошибка сохранения";
        }
    }

    private void button(String label, int y, Runnable action) {
        addDrawableChild(ButtonWidget.builder(Text.literal(label), b -> action.run())
                .dimensions(width / 2 + 90, y, 70, 20).build());
    }

    @Override
    protected void init() {
        button("Сохранить", 30, this::save);
        button("Очистить", 54, () -> {
            for (int[] column : pixels) java.util.Arrays.fill(column, 0);
        });
        button("Назад", 78, () -> client.setScreen(new SkinScreen()));
    }

    private boolean paint(double mouseX, double mouseY) {
        int left = width / 2 - 80;
        int x = (int) Math.floor((mouseX - left) / CELL);
        int y = (int) Math.floor((mouseY - 30) / CELL);
        if (x >= 0 && x < 16 && y >= 0 && y < 16) {
            pixels[x][y] = color;
            return true;
        }
        int px = (int) Math.floor((mouseX - (left - 50)) / 20);
        int py = (int) Math.floor((mouseY - 30) / 20);
        int index = py * 2 + px;
        if (px >= 0 && px < 2 && py >= 0 && index < PALETTE.length) {
            color = PALETTE[index];
            return true;
        }
        return false;
    }

    @Override
    public boolean mouseClicked(double mouseX, double mouseY, int button) {
        return paint(mouseX, mouseY) || super.mouseClicked(mouseX, mouseY, button);
    }

    @Override
    public boolean mouseDragged(double mouseX, double mouseY, int button, double dx, double dy) {
        return paint(mouseX, mouseY) || super.mouseDragged(mouseX, mouseY, button, dx, dy);
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        super.render(context, mouseX, mouseY, delta);
        int left = width / 2 - 80;
        for (int x = 0; x < 16; x++) {
            for (int y = 0; y < 16; y++) {
                int shown = (pixels[x][y] >>> 24) == 0 ? ((x + y) % 2 == 0 ? 0xFFB0B0B0 : 0xFF909090) : pixels[x][y];
                context.fill(left + x * CELL, 30 + y * CELL, left + x * CELL + CELL, 30 + y * CELL + CELL, shown);
            }
        }
        for (int i = 0; i < PALETTE.length; i++) {
            int x = left - 50 + (i % 2) * 20;
            int y = 30 + (i / 2) * 20;
            context.fill(x, y, x + 18, y + 18, PALETTE[i] == color ? 0xFFFFFF00 : 0xFF000000);
            context.fill(x + 2, y + 2, x + 16, y + 16, PALETTE[i] == 0 ? 0xFFB0B0B0 : PALETTE[i]);
            if (PALETTE[i] == 0) context.drawCenteredTextWithShadow(textRenderer, "X", x + 9, y + 5, 0xFFFFFF);
        }
        context.drawCenteredTextWithShadow(textRenderer, "Нарисуйте свою текстуру", width / 2, 14, 0xFFFFFF);
        context.drawCenteredTextWithShadow(textRenderer, message, width / 2, 200, 0xFFFF55);
    }

    @Override
    public boolean shouldPause() {
        return false;
    }
}
