include_guard(GLOBAL)

set(JY_APP_PRODUCT "jytek" CACHE STRING "Product overlay name to apply before collecting sources")

function(jy_app_run_product_sync command)
    execute_process(
        COMMAND "${Python3_EXECUTABLE}" "${PROJECT_ROOT}/scripts/product_sync.py" "${command}"
        WORKING_DIRECTORY "${PROJECT_ROOT}"
        RESULT_VARIABLE _product_sync_result
    )
    if(NOT _product_sync_result EQUAL 0)
        message(FATAL_ERROR "product_sync.py ${command} failed with exit code ${_product_sync_result}")
    endif()
endfunction()

function(jy_app_apply_product_overlay)
    if(JY_APP_PRODUCT STREQUAL "clean")
        message(FATAL_ERROR
            "JY_APP_PRODUCT=clean only removes product overlay files and cannot produce a build. "
            "Use a product name, for example -DJY_APP_PRODUCT=jytek.")
    elseif(NOT JY_APP_PRODUCT STREQUAL "")
        message(STATUS "Applying product overlay: ${JY_APP_PRODUCT}")
        jy_app_run_product_sync(clean)
        jy_app_run_product_sync("${JY_APP_PRODUCT}")
    endif()
endfunction()

function(jy_app_configure_product_sync target_name)
    set(_sync_stamp "${CMAKE_CURRENT_BINARY_DIR}/${target_name}_product_sync.stamp")
    set(_product_files)
    set(_root_files)
    foreach(_product_dir IN LISTS PRODUCT_RESOURCE_DIRS)
        file(GLOB _overlays CONFIGURE_DEPENDS LIST_DIRECTORIES false
            "${_product_dir}/StringPool.csv" "${_product_dir}/StringPool.append.csv"
            "${_product_dir}/apps/home/home_cfg.c"
        )
        list(APPEND _product_files ${_overlays})
        foreach(_destination IN ITEMS "lfsd" "lfsc/system/images" "lfsc/system/audio")
            get_filename_component(_tree "${_destination}" NAME)
            set(_source "${_product_dir}/${_tree}")
            file(GLOB_RECURSE _relative_files CONFIGURE_DEPENDS LIST_DIRECTORIES false
                RELATIVE "${_source}" "${_source}/*"
            )
            foreach(_relative IN LISTS _relative_files)
                list(APPEND _product_files "${_source}/${_relative}")
                list(APPEND _root_files "${PROJECT_ROOT}/${_destination}/${_relative}")
            endforeach()
        endforeach()
    endforeach()
    list(REMOVE_DUPLICATES _root_files)
    add_custom_command(
        OUTPUT "${_sync_stamp}"
        BYPRODUCTS
            "${PROJECT_ROOT}/ui.res.json"
            "${PROJECT_ROOT}/StringPool.csv"
            "${PROJECT_ROOT}/apps/home/home_cfg.c"
            ${_root_files}
        COMMAND "${Python3_EXECUTABLE}"
                "${PROJECT_ROOT}/scripts/product_sync.py"
                "${JY_APP_PRODUCT}"
        COMMAND ${CMAKE_COMMAND} -E touch "${_sync_stamp}"
        DEPENDS
            "${PROJECT_ROOT}/scripts/product_sync.py"
            "${PROJECT_ROOT}/scripts/product_manifest.py"
            ${PRODUCT_MANIFEST_INPUTS}
            ${_product_files}
        WORKING_DIRECTORY "${PROJECT_ROOT}"
        COMMENT "Syncing ${JY_APP_PRODUCT} product resources"
        VERBATIM
    )
    add_custom_target(${target_name}_product_sync DEPENDS "${_sync_stamp}")
    add_dependencies(${target_name} ${target_name}_product_sync)
    set_property(TARGET ${target_name} APPEND PROPERTY LINK_DEPENDS "${_sync_stamp}")
endfunction()

function(jy_app_resolve_left_romfs output_var)
    set(_selected_left_romfs "${PROJECT_ROOT}/left_romfs")
    set(_left_romfs_source "repository default")
    set(_product_dirs ${PRODUCT_RESOURCE_DIRS})
    list(REVERSE _product_dirs)
    foreach(_product_dir IN LISTS _product_dirs)
        file(GLOB _product_left_romfs CONFIGURE_DEPENDS LIST_DIRECTORIES true
            "${_product_dir}/left_romfs"
        )
        if(IS_DIRECTORY "${_product_left_romfs}")
            set(_selected_left_romfs "${_product_left_romfs}")
            set(_left_romfs_source "product override")
            break()
        endif()
    endforeach()

    message(STATUS
        "Selected left ROMFS (${_left_romfs_source}): ${_selected_left_romfs}")
    set(${output_var} "${_selected_left_romfs}" PARENT_SCOPE)
endfunction()
