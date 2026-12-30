package neonskins;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.client.render.RenderLayer;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;

public class SkinScreen extends Screen {
    private static final String[] TABS = {"Мечи", "Броня", "Жемчуг", "Тотемы", "Булавы"};
    private static final String[] KINDS = {"sword", "chestplate", "pearl", "totem", "mace"};
    private static final String[] NAMES = {"Алый", "Красный", "Рубин", "Бордо", "Огонь", "Малина", "Вишня", "Гранат", "Графит", "Уголь", "Ночь", "Пепел", "Тьма с красным", "Кровавый", "Чёрный", "Дым", "Белый", "Снег", "Серебро", "Светло-серый"};
    private static final String[] STYLES = {"", " · полосы", " · блеск", " · узор"};
    private static final int TOTAL = 80;
    private static final int PER_PAGE = 12;
    private static int page = 0;
    private static boolean pvp = false;
    private static boolean hd = false;
    private static int hdPage = 0;
    private static final String[] HD_NAMES = {"Прямой", "Лист", "Тесак", "Зазубрины", "Тонкий", "Клык", "Катана"};
    private static final String[] HD_COLORS = {"красный", "чёрный", "бордо", "белый"};
    private static final String[] PVP_NAMES = {"Алый", "Красный", "Рубин", "Бордо", "Огонь", "Малина", "Вишня", "Белый"};

    private int first() {
        return hd ? 136 + hdPage * PER_PAGE : pvp ? 128 : page * PER_PAGE;
    }

    private int shown() {
        return hd ? Math.min(PER_PAGE, 28 - hdPage * PER_PAGE) : pvp ? PVP_NAMES.length : Math.min(PER_PAGE, TOTAL - page * PER_PAGE);
    }
    private static int tab = 0;

    public SkinScreen() {
        super(Text.literal("Neon Skins"));
    }

    private int selected() {
        Config c = Config.current;
        return switch (tab) {
            case 0 -> c.sword;
            case 1 -> c.armor;
            case 2 -> c.pearl;
            case 3 -> c.totem;
            default -> c.mace;
        };
    }

    private void select(int value) {
        Config c = Config.current;
        switch (tab) {
            case 0 -> c.sword = value;
            case 1 -> c.armor = value;
            case 2 -> c.pearl = value;
            case 3 -> c.totem = value;
            default -> c.mace = value;
        }
        Config.save();
        clearAndInit();
    }

    @Override
    protected void init() {
        for (int i = 0; i < TABS.length; i++) {
            int index = i;
            String label = i == tab ? "> " + TABS[i] + " <" : TABS[i];
            addDrawableChild(ButtonWidget.builder(Text.literal(label), b -> {
                tab = index;
                hd = false;
                clearAndInit();
            }).dimensions(width / 2 - 154 + i * 62, 10, 60, 20).build());
        }
        for (int i = 0; i < shown(); i++) {
            int index = first() + i;
            String label = (selected() == index ? "✔ " : "") + (index >= 136 ? HD_NAMES[(index - 136) % 7] + " · " + HD_COLORS[(index - 136) / 7] : index >= 128 ? "PvP " + PVP_NAMES[index - 128] : NAMES[index % 20] + STYLES[index / 20]);
            addDrawableChild(ButtonWidget.builder(Text.literal(label), b -> select(index))
                    .dimensions(width / 2 - 154 + (i % 2) * 156, 40 + (i / 2) * 24, 152, 20).build());
        }
        int pages = (TOTAL + PER_PAGE - 1) / PER_PAGE;
        if (tab != 1) {
            addDrawableChild(ButtonWidget.builder(Text.literal("Редактор"),
                    b -> client.setScreen(new EditorScreen(KINDS[tab])))
                    .dimensions(width / 2 - 154, 208, 74, 20).build());
        }
        if (tab == 0) {
            addDrawableChild(ButtonWidget.builder(Text.literal(hd ? "Все стили" : "HD мечи"), b -> {
                hd = !hd;
                clearAndInit();
            }).dimensions(width / 2 + 80, 208, 74, 20).build());
        }
        addDrawableChild(ButtonWidget.builder(Text.literal(pvp ? "Все стили" : "PvP набор"), b -> {
            pvp = !pvp;
            hd = false;
            clearAndInit();
        }).dimensions(width / 2 - 50, 188, 100, 20).build());
        addDrawableChild(ButtonWidget.builder(Text.literal("< Назад"), b -> {
            if (hd) hdPage = (hdPage + 2) % 3; else page = (page + pages - 1) % pages;
            clearAndInit();
        }).dimensions(width / 2 - 154, 188, 100, 20).build());
        addDrawableChild(ButtonWidget.builder(Text.literal("Дальше >"), b -> {
            if (hd) hdPage = (hdPage + 1) % 3; else page = (page + 1) % pages;
            clearAndInit();
        }).dimensions(width / 2 + 54, 188, 100, 20).build());
        addDrawableChild(ButtonWidget.builder(Text.literal("Обычный вид"), b -> select(-1))
                .dimensions(width / 2 - 75, 208, 73, 20).build());
        addDrawableChild(ButtonWidget.builder(Text.literal("Качество " + Config.current.res + "x"), b -> {
            int res = Config.current.res;
            Config.current.res = res == 8 ? 16 : res == 16 ? 32 : res == 32 ? 64 : 8;
            Config.save();
            clearAndInit();
        }).dimensions(width / 2 + 2, 208, 74, 20).build());
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        super.render(context, mouseX, mouseY, delta);
        for (int i = 0; i < shown(); i++) {
            Identifier icon = Identifier.of("neonskins", "textures/item/" + KINDS[tab] + "_" + (first() + i) + Skins.suffix() + ".png");
            context.drawTexture(RenderLayer::getGuiTextured, icon,
                    width / 2 - 152 + (i % 2) * 156, 42 + (i / 2) * 24, 0, 0, 16, 16, 16, 16);
        }
        context.drawCenteredTextWithShadow(textRenderer, hd ? "HD " + (hdPage + 1) + " / 3" : (page + 1) + " / " + ((TOTAL + PER_PAGE - 1) / PER_PAGE),
                width / 2, 31, 0xFFFFFF);
    }

    @Override
    public boolean shouldPause() {
        return false;
    }
}
