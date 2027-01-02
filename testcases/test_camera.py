import allure

from common.conf_handler import config
from common.data_handler import load_test_data
from page_objects.camera_page import CameraConfigPage

DATA = load_test_data()["camera"]


@allure.feature("相机配置")
class TestCameraWeb:

    @allure.story("默认配置回显")
    def test_default_preview(self, page):
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        preview = cam.current_preview()
        assert DATA["default"]["resolution"] in preview, "默认分辨率应为 1080P"
        assert f"{DATA['default']['fps']}fps" in preview, "默认帧率应为 30fps"
        assert "水印关闭" in preview, "默认水印应为关闭"

    @allure.story("分辨率帧率 + 水印完整配置")
    def test_camera_full_config(self, page):
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        cam.set_camera_param(DATA["default"]["resolution"], DATA["default"]["fps"])
        cam.toggle_watermark()
        cam.select_watermark_position(DATA["position"]["bottom"])
        cam.save_config()

        assert "配置保存成功" in cam.tip_text(), "应提示配置保存成功"
        preview = cam.current_preview()
        assert DATA["default"]["resolution"] in preview, "分辨率回显应与配置一致"
        assert f"{DATA['default']['fps']}fps" in preview, "帧率回显应与配置一致"
        assert "水印开启" in preview, "水印回显应为开启"
        assert DATA["position"]["bottom_text"] in preview, "水印位置回显应为底部"

    @allure.story("切换到 4K 分辨率")
    def test_camera_switch_4k(self, page):
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        cam.set_camera_param(DATA["high"]["resolution"], DATA["high"]["fps"])
        cam.save_config()

        assert "配置保存成功" in cam.tip_text()
        preview = cam.current_preview()
        assert DATA["high"]["resolution"] in preview, "分辨率应切换为 4K"
        assert f"{DATA['high']['fps']}fps" in preview, "帧率应切换为 60fps"
        assert "水印关闭" in preview, "未开启水印时应回显关闭"

    @allure.story("帧率下限边界值")
    def test_camera_low_boundary(self, page):
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        cam.set_camera_param(DATA["low"]["resolution"], DATA["low"]["fps"])
        cam.save_config()

        assert "配置保存成功" in cam.tip_text(), "15fps 属于合法下限，应保存成功"
        preview = cam.current_preview()
        assert DATA["low"]["resolution"] in preview
        assert f"{DATA['low']['fps']}fps" in preview

    @allure.story("帧率超出上限被拦截")
    def test_camera_fps_over_limit(self, page):
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        cam.set_fps(DATA["over_limit_fps"])
        cam.save_config()

        assert "15-60" in cam.tip_text(), "超出上限应提示帧率范围"
        preview = cam.current_preview()
        assert f"{DATA['over_limit_fps']}fps" not in preview, "非法帧率不应写入回显"
        assert f"{DATA['default']['fps']}fps" in preview, "回显应保持原值"

    @allure.story("帧率低于下限被拦截")
    def test_camera_fps_under_limit(self, page):
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        cam.set_fps(DATA["under_limit_fps"])
        cam.save_config()

        assert "15-60" in cam.tip_text(), "低于下限应提示帧率范围"
        preview = cam.current_preview()
        assert f"{DATA['under_limit_fps']}fps" not in preview, "非法帧率不应写入回显"

    @allure.story("帧率 0 与负数被拦截")
    def test_camera_fps_non_positive(self, page):
        """0 与 -5 都不在 15-60 之间：提示帧率范围，回显仍是保存过的 30fps"""
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        for fps in DATA["non_positive_fps"]:
            cam.set_fps(fps)
            cam.save_config()

            assert "15-60" in cam.tip_text(), f"{fps}fps 应提示帧率范围"
            preview = cam.current_preview()
            assert preview.split(" / ")[1] == f"{DATA['default']['fps']}fps", "回显帧率保持 30fps"

    @allure.story("三档分辨率遍历")
    def test_camera_resolution_traverse(self, page):
        """720P → 1080P → 4K 逐档切换并保存，回显分辨率跟随当前档，帧率保持 30fps"""
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        for resolution in DATA["resolution_options"]:
            cam.set_resolution(resolution)
            cam.save_config()
            preview = cam.current_preview()

            assert preview.split(" / ")[0] == resolution, f"回显分辨率应为 {resolution}"
            assert f"{DATA['default']['fps']}fps" in preview, "只改分辨率时帧率保持 30fps"

    @allure.story("帧率为空时的提示")
    def test_camera_fps_empty(self, page):
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        cam.set_fps("")
        cam.save_config()

        assert "帧率不能为空" in cam.tip_text(), "空帧率应单独提示"

    @allure.story("水印关闭时位置不可选")
    def test_camera_position_disabled(self, page):
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        assert cam.is_position_disabled(), "未开启水印时位置下拉应为禁用状态"

    @allure.story("开启水印后可选择位置")
    def test_camera_position_enabled(self, page):
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        cam.toggle_watermark()
        assert not cam.is_position_disabled(), "开启水印后位置下拉应可用"

        cam.select_watermark_position(DATA["position"]["top"])
        cam.save_config()

        preview = cam.current_preview()
        assert "水印开启" in preview
        assert DATA["position"]["top_text"] in preview, "位置回显应为顶部"

    @allure.story("关闭水印后位置回显复位")
    def test_camera_watermark_off(self, page):
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        cam.toggle_watermark()
        cam.toggle_watermark()
        assert cam.is_position_disabled(), "关闭水印后位置下拉应恢复禁用"

        cam.save_config()
        preview = cam.current_preview()
        assert "水印关闭" in preview, "关闭水印后回显应为关闭"
        assert DATA["position"]["top_text"] not in preview, "关闭水印后不应残留位置文案"

    @allure.story("开启水印后帧率仍受校验")
    def test_camera_watermark_fps_still_checked(self, page):
        """水印开启只放开位置下拉，帧率校验不因此放宽：61fps 仍提示 15-60，回显保持水印关闭"""
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        cam.toggle_watermark()
        cam.select_watermark_position(DATA["position"]["top"])
        cam.set_fps(DATA["over_limit_fps"])
        cam.save_config()

        assert "15-60" in cam.tip_text(), "开启水印后非法帧率仍应提示帧率范围"
        preview = cam.current_preview()
        assert f"{DATA['over_limit_fps']}fps" not in preview, "非法帧率不应写入回显"
        assert "水印关闭" in preview, "保存被拦截时水印不应生效"

    @allure.story("保存提示下次进入复位")
    def test_camera_tip_hidden_on_reenter(self, page):
        """保存成功后提示条可见，重新进入页面时提示条回到未显示的初始状态"""
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        cam.set_camera_param(DATA["default"]["resolution"], DATA["default"]["fps"])
        cam.save_config()
        assert cam.is_tip_visible(), "保存后提示条应可见"
        assert "配置保存成功" in cam.tip_text()

        cam.reload_page()
        assert not cam.is_tip_visible(), "重新进入页面时提示条应复位为隐藏"

    @allure.story("未保存的配置不生效")
    def test_camera_unsaved_change(self, page):
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        cam.set_camera_param(DATA["high"]["resolution"], DATA["high"]["fps"])
        assert "4K" in cam.page.locator(cam.resolution_select).input_value(), "下拉应已切到 4K"

        cam.reload_page()
        preview = cam.current_preview()
        assert DATA["default"]["resolution"] in preview, "重新进入页面后应回到已保存的配置"
        assert DATA["high"]["resolution"] not in preview, "未保存的分辨率不应生效"

    @allure.story("未登录访问配置页跳转登录")
    def test_camera_requires_login(self, anon_page):
        anon_page.goto(f"{config.base_url}/camera")
        assert "/login" in anon_page.url, "未登录访问配置页应跳转到登录页"

    @allure.story("帧率上限边界值")
    def test_camera_fps_upper_boundary(self, page):
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        cam.set_camera_param(DATA["default"]["resolution"], DATA["upper_limit_fps"])
        cam.save_config()

        assert "配置保存成功" in cam.tip_text(), "60fps 属于合法上限，应保存成功"
        preview = cam.current_preview()
        assert f"{DATA['upper_limit_fps']}fps" in preview, "回显帧率应为 60fps"

    @allure.story("连续保存以最后一次为准")
    def test_camera_resave_takes_effect(self, page):
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        cam.set_camera_param(DATA["high"]["resolution"], DATA["high"]["fps"])
        cam.save_config()

        cam.set_camera_param(DATA["second"]["resolution"], DATA["second"]["fps"])
        cam.save_config()

        preview = cam.current_preview()
        assert DATA["second"]["resolution"] in preview, "回显分辨率应切换为 720P"
        assert f"{DATA['second']['fps']}fps" in preview, "回显帧率应为 15fps"
        assert DATA["high"]["resolution"] not in preview, "上一次保存的 4K 不应残留在回显里"

    @allure.story("水印位置 top→bottom 连续切换")
    def test_camera_watermark_position_switch(self, page):
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        cam.toggle_watermark()
        cam.select_watermark_position(DATA["position"]["top"])
        cam.save_config()
        first = cam.current_preview()
        assert DATA["position"]["top_text"] in first, "第一次保存应回显顶部"
        assert DATA["position"]["bottom_text"] not in first, "此时不应回显底部"

        cam.select_watermark_position(DATA["position"]["bottom"])
        cam.save_config()
        second = cam.current_preview()
        assert DATA["position"]["bottom_text"] in second, "第二次保存应回显底部"
        assert DATA["position"]["top_text"] not in second, "切换后不应残留顶部文案"

    @allure.story("分辨率切换不影响帧率回显")
    def test_camera_resolution_switch_keeps_fps(self, page):
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        cam.set_camera_param(DATA["low"]["resolution"], DATA["low"]["fps"])
        cam.save_config()

        cam.set_resolution(DATA["high"]["resolution"])
        cam.save_config()

        preview = cam.current_preview()
        assert DATA["high"]["resolution"] in preview, "分辨率应切换为 4K"
        assert f"{DATA['low']['fps']}fps" in preview, "只改分辨率时帧率应保持上一次的 15fps"

    @allure.story("水印位置默认值")
    def test_camera_watermark_position_default(self, page):
        """首次进入配置页水印关闭、位置下拉禁用，默认选项为底部；开启后直接保存回显底部"""
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        assert cam.is_position_disabled(), "未开启水印时位置下拉应为禁用"
        assert (
            cam.page.locator(cam.watermark_position).input_value()
            == DATA["watermark_default"]["position"]
        ), "水印位置默认值应为底部"

        cam.toggle_watermark()
        cam.save_config()

        preview = cam.current_preview()
        assert "水印开启" in preview, "开启水印后回显应为开启"
        assert DATA["watermark_default"]["position_text"] in preview, "未改动位置直接保存应回显底部"

    @allure.story("保存后的改动未提交不回写回显")
    def test_camera_unsaved_change_keeps_saved_preview(self, page):
        """先保存 4K / 60fps / 水印顶部，再改帧率与位置但不点保存，回显仍是上次保存的配置"""
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        cam.set_camera_param(DATA["high"]["resolution"], DATA["high"]["fps"])
        cam.toggle_watermark()
        cam.select_watermark_position(DATA["position"]["top"])
        cam.save_config()

        cam.set_fps(DATA["default"]["fps"])
        cam.select_watermark_position(DATA["position"]["bottom"])

        preview = cam.current_preview()
        assert DATA["high"]["resolution"] in preview, "回显分辨率应保持 4K"
        assert f"{DATA['high']['fps']}fps" in preview, "未保存的帧率改动不应回显"
        assert DATA["position"]["top_text"] in preview, "未保存的位置改动不应回显"
        assert DATA["position"]["bottom_text"] not in preview, "回显不应出现未保存的底部文案"

    @allure.story("分辨率与帧率组合保存")
    def test_camera_resolution_fps_matrix(self, page):
        """四组分辨率与帧率组合逐组保存，回显的分辨率与帧率都跟着当次保存走"""
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        for combo in DATA["resolution_fps_matrix"]:
            cam.set_camera_param(combo["resolution"], combo["fps"])
            cam.save_config()
            preview = cam.current_preview()

            assert "配置保存成功" in cam.tip_text(), f"{combo['resolution']} / {combo['fps']}fps 应保存成功"
            assert preview.split(" / ")[0] == combo["resolution"], (
                f"回显分辨率应为 {combo['resolution']}"
            )
            assert preview.split(" / ")[1] == f"{combo['fps']}fps", (
                f"回显帧率应为 {combo['fps']}fps"
            )

    @allure.story("水印位置非法值被拦")
    def test_camera_invalid_watermark_position(self, page):
        """位置下拉取到 top/bottom 之外的档位时保存被拦，提示位置不合法，回显仍是上次保存的配置"""
        cam = CameraConfigPage(page)
        cam.enter_camera_page()

        cam.set_camera_param(DATA["high"]["resolution"], DATA["high"]["fps"])
        cam.save_config()
        saved = cam.current_preview()

        cam.toggle_watermark()
        cam.inject_invalid_position(DATA["invalid_position"])
        cam.save_config()

        assert "水印位置不合法" in cam.tip_text(), "非法位置应提示水印位置不合法"
        preview = cam.current_preview()
        assert preview == saved, "回显应保持上一次保存的配置"
        assert "水印开启" not in preview, "非法位置不应让水印生效"
