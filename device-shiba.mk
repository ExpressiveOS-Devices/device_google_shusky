#
# SPDX-FileCopyrightText: 2021 The Android Open-Source Project
# SPDX-FileCopyrightText: 2026 The ExpressiveOS Project
# SPDX-License-Identifier: Apache-2.0
#

# Normalize GMS / microG / Vanilla mode before aosp_shiba.mk caches device-shiba.mk
WITH_MICROG ?= false
ifeq ($(WITH_MICROG),true)
WITH_GMS := false
endif
WITH_GMS ?= true

# Inherit from zuma
include device/google/zuma/common.mk

# Fingerprint
PRODUCT_COPY_FILES += \
    frameworks/native/data/etc/android.hardware.fingerprint.xml:$(TARGET_COPY_OUT_VENDOR)/etc/permissions/android.hardware.fingerprint.xml

# GPS
PRODUCT_PACKAGES += \
    android.hardware.sensors-V2-ndk.vendor:64

# Overlays
PRODUCT_PACKAGES += \
    FrameworkResOverlayVendorShusky \
    PixelNfcOverlayShusky \
    PixelWifiOverlay2023Shusky

PRODUCT_PACKAGES += \
    DMServiceOverlayVendorShiba \
    FrameworkResOverlayProductShiba \
    FrameworkResOverlayVendorShiba \
    PixelDisplayServiceOverlayProductShiba \
    PixelNfcOverlayShiba \
    SettingsGoogleShibaOverlay \
    SettingsShibaOverlay \
    SystemUIGoogleOverlayVendorShiba

# PowerShare
include hardware/google/pixel/eos_powershare/device.mk

# Preinstalled packages
PRODUCT_COPY_FILES += \
    $(DEVICE_PATH)/sysconfig/preinstalled-packages-prebuilt-product.xml:$(TARGET_COPY_OUT_PRODUCT)/etc/sysconfig/preinstalled-packages-prebuilt-product.xml \
    $(DEVICE_PATH)/sysconfig/preinstalled-packages-prebuilt-system_ext.xml:$(TARGET_COPY_OUT_SYSTEM_EXT)/etc/sysconfig/preinstalled-packages-prebuilt-system_ext.xml

# Properties
TARGET_PRODUCT_PROP += $(DEVICE_PATH)/$(DEVICE_CODENAME)/product.prop
TARGET_VENDOR_PROP += $(DEVICE_PATH)/$(DEVICE_CODENAME)/vendor.prop

# Recovery
PRODUCT_COPY_FILES += \
    $(DEVICE_PATH)/recovery/init.recovery.device.rc:$(TARGET_COPY_OUT_RECOVERY)/root/init.recovery.shiba.rc

PRODUCT_PACKAGES += \
    init.recovery.shiba.touch.rc

# Soong namespaces
PRODUCT_SOONG_NAMESPACES += \
    $(DEVICE_PATH)

# Window extensions
$(call inherit-product, $(SRC_TARGET_DIR)/product/window_extensions.mk)

# Adaptive Connectivity Services (SCONE) and Google Fi (Tycho)
ifeq ($(WITH_GMS),true)
PRODUCT_PACKAGES += \
    SCONE-v77459 \
    Tycho

# Keep Google Play services from preparing Google's OTAs (sysconfig/disable-google-ota.xml).
PRODUCT_COPY_FILES += \
    $(DEVICE_PATH)/sysconfig/disable-google-ota.xml:$(TARGET_COPY_OUT_PRODUCT)/etc/sysconfig/disable-google-ota.xml
endif

# NFC on after a clean flash, as stock
PRODUCT_PACKAGES += \
    NfcOverlayShiba

# Values stock shiba (CP4A.261205.008.B2) sets that our build left at the AOSP default
PRODUCT_PACKAGES += \
    FrameworkResOverlayStockShiba \
    SettingsOverlayStockShiba \
    WifiOverlayStockShiba

ifeq ($(WITH_GMS),true)
PRODUCT_PACKAGES += \
    MediaProviderOverlayStockShiba \
    SystemUIOverlayStockShiba
endif

# Wild Kernels' boot (EOS_WILD_BOOT, BoardConfig)
ifneq ($(EOS_WILD_BOOT),)
PRODUCT_OTA_ENFORCE_VINTF_KERNEL_REQUIREMENTS := false
endif

# Pixel experience feature flags on builds without vendor/gms
ifneq ($(WITH_GMS),true)
PRODUCT_COPY_FILES += \
    $(DEVICE_PATH)/sysconfig/pixel-experience-vanilla.xml:$(TARGET_COPY_OUT_PRODUCT)/etc/sysconfig/pixel-experience-vanilla.xml
endif

# GMS-dependent Google AI / Hotword / Now Playing / Google Camera blobs
ifeq ($(WITH_GMS),true)
$(call inherit-product-if-exists, vendor/google/shiba-gms/shiba-gms-vendor.mk)
endif
