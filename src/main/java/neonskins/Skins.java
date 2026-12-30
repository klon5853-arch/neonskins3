package neonskins;

import net.minecraft.client.MinecraftClient;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.registry.tag.ItemTags;
import net.minecraft.util.Identifier;

public class Skins {
    /** Возвращает новую модель только для предметов из вашего инвентаря. */
    public static Identifier model(ItemStack stack, Identifier original) {
        if (!isOwn(stack)) return original;
        Config c = Config.current;
        if (stack.isIn(ItemTags.SWORDS)) return pick("sword", c.sword, original);
        if (stack.isIn(ItemTags.HEAD_ARMOR)) return pick("helmet", c.armor, original);
        if (stack.isIn(ItemTags.CHEST_ARMOR)) return pick("chestplate", c.armor, original);
        if (stack.isIn(ItemTags.LEG_ARMOR)) return pick("leggings", c.armor, original);
        if (stack.isIn(ItemTags.FOOT_ARMOR)) return pick("boots", c.armor, original);
        if (stack.isOf(Items.ENDER_PEARL)) return pick("pearl", c.pearl, original);
        if (stack.isOf(Items.TOTEM_OF_UNDYING)) return pick("totem", c.totem, original);
        if (stack.isOf(Items.MACE)) return pick("mace", c.mace, original);
        return original;
    }

    private static Identifier pick(String kind, int variant, Identifier original) {
        if (variant == 200 && (kind.equals("sword") || kind.equals("mace") || kind.equals("pearl") || kind.equals("totem"))) {
            return Identifier.of("neonskins", "custom_" + kind);
        }
        return variant < 0 || variant > 163 || (variant >= 80 && variant < 128) ? original : Identifier.of("neonskins", kind + "_" + variant + suffix());
    }

    public static String suffix() {
        int res = Config.current.res;
        return res == 8 || res == 32 || res == 64 ? "_r" + res : "";
    }

    private static boolean isOwn(ItemStack stack) {
        MinecraftClient client = MinecraftClient.getInstance();
        if (client.player == null) return false;
        PlayerInventory inventory = client.player.getInventory();
        for (int i = 0; i < inventory.size(); i++) {
            if (inventory.getStack(i) == stack) return true;
        }
        return false;
    }
}
