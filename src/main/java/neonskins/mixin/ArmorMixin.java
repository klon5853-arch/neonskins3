package neonskins.mixin;

import neonskins.Config;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.render.entity.feature.ArmorFeatureRenderer;
import net.minecraft.client.render.entity.state.BipedEntityRenderState;
import net.minecraft.client.render.entity.state.PlayerEntityRenderState;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.component.type.EquippableComponent;
import net.minecraft.item.equipment.EquipmentAssetKeys;
import net.minecraft.registry.RegistryKey;
import net.minecraft.util.Identifier;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(ArmorFeatureRenderer.class)
public class ArmorMixin {
    @Unique
    private boolean neonskins$own;

    @Inject(method = "render(Lnet/minecraft/client/util/math/MatrixStack;Lnet/minecraft/client/render/VertexConsumerProvider;ILnet/minecraft/client/render/entity/state/BipedEntityRenderState;FF)V",
            at = @At("HEAD"))
    private void neonskins$check(MatrixStack matrices, VertexConsumerProvider consumers, int light,
                                 BipedEntityRenderState state, float a, float b, CallbackInfo ci) {
        MinecraftClient client = MinecraftClient.getInstance();
        neonskins$own = client.player != null && state instanceof PlayerEntityRenderState player
                && player.id == client.player.getId();
    }

    @ModifyVariable(method = "renderArmor", at = @At("STORE"), ordinal = 0)
    private EquippableComponent neonskins$armor(EquippableComponent original) {
        int variant = Config.current.armor;
        if (!neonskins$own || original == null || variant < 0 || variant > 135 || (variant >= 80 && variant < 128)) return original;
        return EquippableComponent.builder(original.slot())
                .model(RegistryKey.of(EquipmentAssetKeys.REGISTRY_KEY, Identifier.of("neonskins", "armor_" + variant)))
                .build();
    }
}
