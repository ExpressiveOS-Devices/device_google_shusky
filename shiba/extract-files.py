#!/usr/bin/env -S PYTHONPATH=../../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: 2024 The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from extract_utils.extract import extract_fns_user_type
from extract_utils.extract_pixel import (
    extract_pixel_factory_image,
    extract_pixel_firmware,
    pixel_factory_image_regex,
    pixel_firmware_regex,
)
from extract_utils.file import FileArgs, FileList
from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
    lib_fixup_remove,
    lib_fixups,
    lib_fixups_user_type,
)
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)

namespace_imports = [
    'hardware/google/av',
    'hardware/google/interfaces',
    'hardware/google/pixel',
]


def lib_fixup_vendor_suffix(lib: str, partition: str, *args, **kwargs):
    return f'{lib}_{partition}' if partition == 'vendor' else None


def lib_fixup_remove_proto_absl_version(lib: str, *args, **kwargs):
    # libprotobuf-cpp-{full,lite}-6.33.5-absl20260526 are the tree's
    # libprotobuf-cpp-{full,lite} modules (same file names)
    return lib.split('-6.33.5-')[0]


lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
    (
        'com.google.edgetpu_app_service-V10-ndk',
        'com.google.edgetpu_vendor_service-V2-ndk',
        'vendor.google.whitechapel.audio.audioext@4.0',
        'vendor.google.whitechapel.audio.extension-V10-ndk',
    ): lib_fixup_vendor_suffix,
    'android.hardware.sensors-V2-ndk': lib_fixup_remove,
    (
        'libprotobuf-cpp-full-6.33.5-absl20260526',
        'libprotobuf-cpp-lite-6.33.5-absl20260526',
    ): lib_fixup_remove_proto_absl_version,
}

blob_fixups: blob_fixups_user_type = {
    'product/etc/felica/common.cfg': blob_fixup()
        .patch_file('osaifu-keitai.patch'),
    'vendor/etc/init/init.modem_logging_control.rc': blob_fixup()
        .regex_replace(' && property:ro.debuggable=0', ''),
    (
        'vendor/etc/init/init.display_logbuffer.rc',
        'vendor/etc/init/init.storage.rc',
    ) : blob_fixup()
        .regex_replace('ro.build.type=userdebug', 'ro.debuggable=1'),
    'vendor/lib64/libspeechenhancer.so': blob_fixup()
        .clear_symbol_version('AHardwareBuffer_allocate')
        .clear_symbol_version('AHardwareBuffer_describe')
        .clear_symbol_version('AHardwareBuffer_lock')
        .clear_symbol_version('AHardwareBuffer_release')
        .clear_symbol_version('AHardwareBuffer_unlock'),
}  # fmt: skip

extract_fns: extract_fns_user_type = {
    pixel_factory_image_regex: extract_pixel_factory_image,
    pixel_firmware_regex: extract_pixel_firmware,
}

module = ExtractUtilsModule(
    'shiba',
    'google',
    device_rel_path='device/google/shusky/shiba',
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=namespace_imports,
    add_generated_carriersettings_file=True,
    add_firmware_proprietary_file=True,
    extract_fns=extract_fns,
)


def fix_vendor_file_list(file_list: FileList):
    # flp.default & gps.default have incorrect SONAME
    # gpsd depends on android.hardware.sensors-V2-ndk & android.hardware.sensors-V3-ndk
    disable_checkelf_file_paths = [
        'vendor/bin/hw/gpsd',
        'vendor/lib64/hw/flp.default.so',
        'vendor/lib64/hw/gps.default.so',
    ]
    for file_path in disable_checkelf_file_paths:
        file_list.get_file(file_path).set_arg(FileArgs.DISABLE_CHECKELF, True)

    file_list.get_file('vendor/etc/vintf/manifest/manifest.xml').set_dst(
        'vendor/etc/vintf/manifest/manifest_mapper_framework.xml'
    )

    module_suffix_file_paths = [
        'vendor/lib64/com.google.edgetpu_app_service-V6-ndk.so',
        'vendor/lib64/com.google.edgetpu_vendor_service-V2-ndk.so',
        'vendor/lib64/vendor.google.whitechapel.audio.audioext@4.0.so',
        'vendor/lib64/vendor.google.whitechapel.audio.extension-V8-ndk.so',
    ]

    for file_path in module_suffix_file_paths:
        file_list.get_file(file_path).set_arg(FileArgs.MODULE_SUFFIX, '_vendor')


module.add_generated_proprietary_file(
    'proprietary-files-vendor.txt',
    partition='vendor',
    skip_file_list_name='skip-files-vendor.txt',
    fix_file_list=fix_vendor_file_list,
)

gms_module = ExtractUtilsModule(
    'shiba-gms',
    'google',
    device_rel_path='device/google/shusky/shiba',
    namespace_imports=namespace_imports,
    lib_fixups=lib_fixups,
    skip_main_proprietary_file=True,
)
gms_module.add_proprietary_file('proprietary-files-gms.txt')

if __name__ == '__main__':
    utils = ExtractUtils(module, [gms_module])
    utils.run()
