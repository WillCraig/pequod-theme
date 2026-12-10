#!/usr/bin/env python3
"""Generate the Pequod theme resources (.theme.json + .icls) for all variants.

Run:  python3 tools/generate_themes.py
Outputs are written into src/main/resources/. Contrast ratios for the main
text/syntax colours are printed so palette tweaks stay readable all day.
"""
import json
import pathlib
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
RES = ROOT / "src/main/resources"

# ---------------------------------------------------------------- contrast --
def _lum(hexc):
    hexc = hexc.lstrip("#")
    rgb = [int(hexc[i:i+2], 16) / 255 for i in (0, 2, 4)]
    rgb = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]

def contrast(a, b):
    la, lb = _lum(a), _lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)

def lerp(a, b, t):
    a, b = a.lstrip("#"), b.lstrip("#")
    out = []
    for i in (0, 2, 4):
        x, y = int(a[i:i+2], 16), int(b[i:i+2], 16)
        out.append(round(x + (y - x) * t))
    return "#{:02X}{:02X}{:02X}".format(*out)

def ramp(deep, bright, n):
    return {i + 1: lerp(deep, bright, i / (n - 1)) for i in range(n)}

# ---------------------------------------------------------------- palettes --
PEQUOD = dict(
    name="Pequod Night", file="PequodNight", dark=True, parent="Darcula",
    scheme_parent="Darcula",
    abyss="#08131D", editor="#0D1F2E", gutter="#0A1A28", panel="#102636",
    panelRaised="#17344B", panelInset="#0B1C2A", line="#22455F", lineSoft="#1A354B",
    ink="#DCE8E4", inkSoft="#ACC3C6", inkMuted="#819EAB", bone="#EDE3C8", whale="#F6F0DD",
    brass="#D9A441", brassBright="#EFC25E", brassDeep="#8C6414", lantern="#E8A33D",
    sea="#2DD4BF", seaBright="#7CF5DC", chart="#60BAFB", buoy="#FF907A",
    error="#FF6B5E", warn="#FFE53D", info="#3DC5FF", ok="#38FA52",
    selBg="#5D11D0", selFg="#F6F0DD", caret="#3DC5FF", caretRow="#132E44",
    lineNum="#7593A3", indent="#1E3D55", whitespace="#31546E",
    btnBg="#8C6414", btnFg="#FFF6DE", disabledBg="#0D1F2E", disabledFg="#5F7E8F",
    diffIns="#1E3A24", diffDel="#3D2126", diffMod="#1D3448", diffConf="#4A1F1F",
    searchBg="#FFB02E", searchFg="#2A1800", search2Bg="#0A7B77",
    tabSelected="#2A1B4D",
    fileColors=dict(Yellow="#6E5600", Green="#11662A", Orange="#9A4D00", Rose="#8E1834", Violet="#4C1D95", Blue="#1E40AF", Gray="#17344B"),
    bg_image="icons/whale-abyss.svg", frame_image="icons/frame-whale-abyss.svg",
    editor_transparency=14, frame_transparency=45,
    syntax=dict(  # Dracula-Colorful-inspired, sea-flavored; every hue >=7.4:1 on editor
        text="#DCE8E4", local="#FFB3D9", keyword="#FF85BE", string="#2EFA49", number="#FF9147",
        comment="#95C2C6", doc="#30E8A5", type="#21BCFF", iface="#00FFD4",
        func="#C09DFF", param="#E387FA", field="#82AFFE", static="#92BDE8",
        constant="#FF8D77", annotation="#FFE433", enum="#88F924",
        operator="#85D4E0", punct="#B4A3DC", property="#5BBAFD",
        preproc="#FD7FD7", tag="#00FFE6", attrName="#FFB726",
    ),
    ramp_gray=("#0A1824", "#FFFFFF"), ramp_blue=("#10202E", "#DCEBF5"),
    ramp_green=("#131F16", "#DFF2D8"), ramp_yellow=("#2A2110", "#FFF6DE"),
    ramp_red=("#2E1718", "#FDE3DF"), ramp_orange=("#2E1C12", "#FDEBD8"),
    ramp_purple=("#221D2E", "#E6E0F5"), ramp_teal=("#0F2B28", "#E2F7F2"),
)

PARCHMENT = dict(
    name="Nantucket Parchment", file="NantucketParchment", dark=False, parent="IntelliJ",
    scheme_parent="Default",
    abyss="#5C4A2A", editor="#F8F1DD", gutter="#F0E5C6", panel="#F1E7CB",
    panelRaised="#FBF5E4", panelInset="#EADFC0", line="#BFA87E", lineSoft="#D3BF97",
    ink="#22333E", inkSoft="#3E5461", inkMuted="#54685E", bone="#FFF8E6", whale="#FFFDF4",
    brass="#8A5A12", brassBright="#B7791F", brassDeep="#7A4E0E", lantern="#B7791F",
    sea="#0E7C66", seaBright="#0B6355", chart="#035087", buoy="#9C0049",
    error="#B91C1C", warn="#8A5A00", info="#005377", ok="#15803D",
    selBg="#6212DB", selFg="#FFF8E6", caret="#005377", caretRow="#F0E0B4",
    lineNum="#6E5C3C", indent="#D3BF97", whitespace="#C4AC7D",
    btnBg="#7A4E0E", btnFg="#FFF8E6", disabledBg="#EADFC0", disabledFg="#8A7A5C",
    diffIns="#DCE8C8", diffDel="#F3D3C8", diffMod="#D3E0EA", diffConf="#EFC3B8",
    searchBg="#F7B500", searchFg="#3A2400", search2Bg="#0A7B77",
    tabSelected="#E7E0FA",
    fileColors=dict(Yellow="#FACC15", Green="#4ADE80", Orange="#FB923C", Rose="#FB7185", Violet="#A78BFA", Blue="#60A5FA", Gray="#FBF5E4"),
    bg_image="icons/whale-parchment.svg", frame_image="icons/frame-chart-parchment.svg",
    editor_transparency=20, frame_transparency=40,
    syntax=dict(  # same hues as Pequod, deepened to stay >=7.3:1 on parchment
        text="#22333E", local="#930E47", keyword="#9C0049", string="#025B0E", number="#863600",
        comment="#2F5457", doc="#0D593D", type="#005377", iface="#00594A",
        func="#5400E6", param="#8409A3", field="#0545B4", static="#24507C",
        constant="#9A1A00", annotation="#594D00", enum="#2B5902",
        operator="#23555D", punct="#574288", property="#035087",
        preproc="#96046A", tag="#005950", attrName="#6A4700",
    ),
    ramp_gray=("#22333E", "#FFFEF8"), ramp_blue=("#14575E", "#D9ECEC"),
    ramp_green=("#33502F", "#E4F0D8"), ramp_yellow=("#7A4E0E", "#FFF3D6"),
    ramp_red=("#8A2A24", "#FBE3DC"), ramp_orange=("#8A4A24", "#FBEEDC"),
    ramp_purple=("#4A3A63", "#E8E2F2"), ramp_teal=("#14575E", "#D8EFEA"),
)

STORM = dict(
    name="Ahab's Storm", file="AhabsStorm", dark=True, parent="Darcula",
    scheme_parent="Darcula",
    abyss="#020409", editor="#04070C", gutter="#020409", panel="#0A121E",
    panelRaised="#12202F", panelInset="#050A12", line="#4A7191", lineSoft="#2E4B63",
    ink="#FFFFFF", inkSoft="#DCE9F0", inkMuted="#AAC4D4", bone="#FFF6DE", whale="#FFFFFF",
    brass="#FFC94D", brassBright="#FFDC85", brassDeep="#FFC94D", lantern="#FFB020",
    sea="#33FFDD", seaBright="#7FFFE4", chart="#74C3FB", buoy="#FF9D8A",
    error="#FF9D8A", warn="#FFE852", info="#57CDFF", ok="#51FB68",
    selBg="#6612E4", selFg="#FFFFFF", caret="#57CDFF", caretRow="#10202F",
    lineNum="#9FB6C6", indent="#2E4B63", whitespace="#4A7191",
    btnBg="#FFC94D", btnFg="#000000", disabledBg="#0A121E", disabledFg="#6E8FA3",
    diffIns="#12351E", diffDel="#3D1414", diffMod="#12304A", diffConf="#571414",
    searchBg="#FFE852", searchFg="#000000", search2Bg="#00594A",
    tabSelected="#24104D",
    fileColors=dict(Yellow="#854D0E", Green="#166534", Orange="#9A3412", Rose="#9F1239", Violet="#4C1D95", Blue="#1E40AF", Gray="#12202F"),
    bg_image=None, frame_image=None,  # deliberately calm: no background art
    editor_transparency=0, frame_transparency=0,
    syntax=dict(  # same hues pushed brighter: all >=8:1 on the near-black editor
        text="#FFFFFF", local="#FFC2E3", keyword="#FF8CC2", string="#42FA5B", number="#FF9D5C",
        comment="#A2C9CD", doc="#43EAAD", type="#38C3FF", iface="#14FFD8",
        func="#C5A3FF", param="#E696FB", field="#88B3FE", static="#A2C7EB",
        constant="#FF9985", annotation="#FFE747", enum="#93FA38",
        operator="#95DAE4", punct="#BDAEE0", property="#6DC1FE",
        preproc="#FD8EDC", tag="#14FFE8", attrName="#FFBE3B",
    ),
    ramp_gray=("#050A12", "#FFFFFF"), ramp_blue=("#06121E", "#DFF2FF"),
    ramp_green=("#071A0C", "#E2FFDF"), ramp_yellow=("#332200", "#FFF3C4"),
    ramp_red=("#330A0A", "#FFE3DC"), ramp_orange=("#331A05", "#FFEAD2"),
    ramp_purple=("#160A33", "#F0E4FF"), ramp_teal=("#00332B", "#D2FFF4"),
)

THEMES = [PEQUOD, PARCHMENT, STORM]

# ------------------------------------------------------------------- UI json --
def build_ui(p):
    d = p["dark"]
    s = p["syntax"]
    P = lambda k: p[k]
    ui = {}

    ui["*"] = {
        "background": P("panel"), "foreground": P("ink"), "textBackground": P("panelInset"),
        "textForeground": P("ink"), "caretForeground": P("caret"),
        "borderColor": P("line"), "disabledText": P("disabledFg"),
        "disabledForeground": P("disabledFg"), "inactiveForeground": P("inkMuted"),
        "disabledBackground": P("disabledBg"), "disabledBorderColor": P("lineSoft"),
        "inactiveBackground": P("panelInset"),
        "selectionBackground": P("selBg"), "selectionForeground": P("selFg"),
        "lightSelectionBackground": P("selBg"), "hoverBackground": P("panelRaised"),
        "selectionInactiveBackground": P("panelRaised"),
        "selectionInactiveForeground": P("inkSoft"),
        "infoForeground": P("inkMuted"), "acceleratorForeground": P("inkMuted"),
        "shortcutForeground": P("inkMuted"), "underlineColor": s["type"],
        "inactiveUnderlineColor": P("line"),
        "focusColor": P("brass"), "separatorColor": P("lineSoft"),
        "separatorForeground": P("inkMuted"), "modifiedItemForeground": P("seaBright" if d else "sea"),
    }
    ui["ActionButton"] = {
        "hoverBackground": P("panelRaised"), "hoverBorderColor": P("line"),
        "pressedBackground": P("lineSoft"), "pressedBorderColor": P("line"),
        "focusedBorderColor": P("brass"), "hoverSeparatorColor": P("line"),
    }
    ui["Badge"] = {"greenOutlineForeground": P("ok"), "greenOutlineBorderColor": P("ok")}
    ui["Bookmark"] = {
        "Mnemonic.iconForeground": P("whale"), "MnemonicAvailable.borderColor": P("inkMuted"),
        "MnemonicAssigned.background": s["keyword"], "MnemonicAssigned.foreground": "#08131D" if d else P("btnFg"),
        "MnemonicCurrent.background": P("sea"),
    }
    ui["Borders.color"] = P("line")
    ui["Borders.ContrastBorderColor"] = P("line")
    ui["Breakpoint.iconHoverAlpha"] = 0.35
    ui["Button"] = {
        "arc": 8, "border": "com.intellij.ide.ui.laf.darcula.ui.DarculaButtonBorder",
        "startBackground": P("panelRaised"), "endBackground": P("panelRaised"),
        "startBorderColor": P("inkMuted"), "endBorderColor": P("inkMuted"),
        "focusedBorderColor": P("panel"), "minimumSize": "72,28",
        "shadowColor": "#00000000", "foreground": P("ink"),
        "default": {
            "foreground": P("btnFg"), "startBackground": P("btnBg"), "endBackground": P("btnBg"),
            "startBorderColor": P("btnBg"), "endBorderColor": P("btnBg"),
            "focusedBorderColor": P("abyss"), "shadowColor": "#00000000",
        },
        "Split": {"default": {"iconColor": P("btnFg"), "separatorColor": P("brassBright")}},
    }
    ui["CheckBox"] = {"borderInsets": "4,4,4,4", "iconSize": 24, "textIconGap": 4}
    ui["SegmentedButton"] = {
        "selectedStartBorderColor": P("inkMuted"), "selectedEndBorderColor": P("inkMuted"),
        "selectedButtonColor": P("panelRaised"), "focusedSelectedButtonColor": P("sea"),
    }
    ui["ComboBox"] = {
        "border": "com.intellij.ide.ui.laf.darcula.ui.DarculaComboBoxBorder",
        "minimumSize": "49,28", "nonEditableBackground": P("panelRaised"),
        "disabledBackground": P("disabledBg"), "disabledForeground": P("disabledFg"),
        "padding": "1,9,1,6",
        "ArrowButton": {"background": P("panel"), "nonEditableBackground": P("panelRaised"),
                          "iconColor": P("inkSoft"), "disabledIconColor": P("disabledFg")},
    }
    ui["Code"] = {
        "Inline": {"backgroundColor": P("inkMuted"), "backgroundOpacity": 15},
        "Block": {"backgroundOpacity": 100, "borderColor": P("lineSoft"),
                  "EditorPane": {"backgroundColor": P("inkMuted"), "backgroundOpacity": 20,
                                 "borderColor": P("lineSoft")}},
    }
    ui["Shortcut"] = {"backgroundOpacity": 0, "borderColor": P("inkMuted")}
    ui["ComboPopup.border"] = "1,1,1,1," + P("line")
    ui["ContextHelp"] = {"fontSizeOffset": {"os.windows": 0}}
    ui["Counter"] = {"background": P("bone"), "foreground": "#102636" if d else "#22333E"}
    ui["Debugger"] = {
        "Variables": {
            "valueForeground": P("brassBright" if d else "brassDeep"),
            "collectingDataForeground": P("inkMuted"),
            "evaluatingExpressionForeground": P("inkMuted"),
            "changedValueForeground": P("chart"),
            "modifyingValueForeground": P("chart"),
            "errorMessageForeground": P("error"),
            "exceptionForeground": P("error"),
            "typeForeground": P("inkMuted"),
        },
        "EvaluateExpression.background": P("panelRaised"),
    }
    ui["DebuggerTabs"] = {"selectedBackground": P("panelRaised")}
    ui["FileColor"] = dict(P("fileColors"))
    ui["Component"] = {
        "arc": 8, "arrowAreaWidth": "28", "borderColor": P("inkMuted"),
        "focusedBorderColor": P("panel"), "focusColor": P("brass"),
        "errorFocusColor": P("error"), "inactiveErrorFocusColor": P("buoy"),
        "warningFocusColor": P("warn"), "inactiveWarningFocusColor": P("brassDeep"),
        "infoForeground": P("info"),
    }
    ui["DragAndDrop"] = {"borderColor": P("brass"), "rowBackground": P("panelRaised")}
    ui["EditorTabs"] = {
        "underlineArc": 4, "underlineHeight": 4, "unselectedAlpha": 0.85, "unselectedBlend": 0.85,
        "background": P("panelInset"), "hoverBackground": P("panel"),
        "hoverInactiveBackground": P("panel"), "inactiveColoredFileBackground": P("panelInset"),
        "underlinedTabBackground": P("panelInset"), "underTabsBorderColor": P("lineSoft"),
        "selectedBackground": P("tabSelected"), "inactiveBackground": P("panelInset"),
    }
    ui["Editor"] = {
        "SearchField": {"background": P("panelInset")},
        "Toolbar": {"borderColor": P("lineSoft")},
        "ToolTip": {
            "foreground": P("ink"), "background": P("panelRaised"), "border": P("line"),
            "errorBackground": P("diffDel"), "errorBorder": P("error"),
            "successBackground": P("diffIns"), "successBorder": P("ok"),
            "warningBackground": P("panelInset"), "warningBorder": P("warn"),
            "iconHoverBackground": P("panelRaised"), "selectionBackground": P("selBg"),
        },
        "Notification": {"background": P("panelRaised"), "foreground": P("ink"),
                         "borderColor": P("line")},
    }
    ui["EditorPane"] = {"background": P("editor"), "foreground": P("ink"),
                        "inactiveBackground": P("panelInset")}
    ui["Label"] = {"foreground": P("ink"), "disabledForeground": P("disabledFg"),
                   "errorForeground": P("error")}
    ui["Label.errorForeground"] = P("error")
    ui["Link"] = {
        "activeForeground": s["type"],
        "hoverForeground": s["type"],
        "pressedForeground": s["type"],
        "visitedForeground": s["func"], "secondaryForeground": s["func"],
        "focusedBorderColor": P("brass"),
    }
    ui["Hyperlink.linkColor"] = s["type"]
    ui["List"] = {
        "rowHeight": 24, "border": "4,0,4,0", "background": P("panel"),
        "foreground": P("ink"), "selectionBackground": P("selBg"), "selectionForeground": P("selFg"),
        "Button": {"separatorColor": P("line"), "separatorInset": 4,
                   "hoverBackground": P("panelRaised"), "leftRightInset": 8},
        "Tag": {"background": P("panelRaised"), "foreground": P("inkSoft")},
    }
    ui["MainMenu"] = {"background": P("panel"), "foreground": P("ink"),
                      "selectionForeground": P("selFg"), "selectionBackground": P("selBg"),
                      "transparentSelectionBackground": P("panelRaised")}
    ui["MenuBar"] = {"background": P("panel"), "borderColor": P("lineSoft")}
    ui["MemoryIndicator"] = {"allocatedBackground": P("panelInset"),
                             "usedBackground": P("chart")}
    ui["Menu"] = {"background": P("panel"), "foreground": P("ink"),
                  "separatorColor": P("lineSoft"), "borderColor": P("line"), "opaque": True}
    ui["MenuItem"] = {"background": P("panel"), "foreground": P("ink"),
                      "acceleratorForeground": P("inkMuted"), "disabledForeground": P("disabledFg")}
    ui["NewUiOnboarding.Dialog.background"] = P("panel")
    ui["Ide.Shadow"] = {
        "borderInsets": "16,16,16,16",
        "top0Color": "#00000000", "top1Color": "#00000020", "bottom0Color": "#00000000",
        "bottom1Color": "#00000020", "left0Color": "#00000000", "left1Color": "#00000020",
        "right0Color": "#00000000", "right1Color": "#00000020", "topLeft0Color": "#00000000",
        "topLeft1Color": "#00000020", "topRight0Color": "#00000000", "topRight1Color": "#00000020",
        "bottomLeft0Color": "#00000000", "bottomLeft1Color": "#00000020",
        "bottomRight0Color": "#00000000", "bottomRight1Color": "#00000020",
    }
    ui["Notification.Shadow"] = {
        "borderInsets": "5,5,5,5",
        "top0Color": "#00000000", "top1Color": "#00000010", "bottom0Color": "#00000000",
        "bottom1Color": "#00000010", "left0Color": "#00000000", "left1Color": "#00000010",
        "right0Color": "#00000000", "right1Color": "#00000010", "topLeft0Color": "#00000000",
        "topLeft1Color": "#00000010", "topRight0Color": "#00000000", "topRight1Color": "#00000010",
        "bottomLeft0Color": "#00000000", "bottomLeft1Color": "#00000010",
        "bottomRight0Color": "#00000000", "bottomRight1Color": "#00000010",
    }
    ui["Notification"] = {
        "background": P("panelRaised"), "borderColor": P("line"), "foreground": P("ink"),
        "linkForeground": P("seaBright" if d else "sea"),
        "iconHoverBackground": P("panelInset"),
        "Button": {"background": P("panelRaised"), "borderColor": P("inkMuted"),
                   "foreground": P("ink")},
        "MoreButton": {"background": P("panel"), "innerBorderColor": P("line"),
                       "foreground": P("inkSoft")},
        "ToolWindow": {
            "errorForeground": P("ink"), "warningForeground": P("ink"), "informativeForeground": P("ink"),
            "errorBackground": P("diffDel"), "errorBorderColor": P("error"),
            "warningBackground": P("panelInset"), "warningBorderColor": P("warn"),
            "informativeBackground": P("diffIns"), "informativeBorderColor": P("ok"),
        },
        "WelcomeScreen.separatorColor": P("line"),
    }
    ui["NotificationsToolwindow"] = {
        "newNotification.background": P("panelRaised"),
        "newNotification.hoverBackground": P("panelRaised"),
        "Notification.hoverBackground": P("panel"),
    }
    ui["OnePixelDivider.background"] = P("lineSoft")
    ui["PasswordField"] = {"border": "com.intellij.ide.ui.laf.darcula.ui.DarculaTextBorderNew",
                           "background": P("panelInset"), "foreground": P("ink")}
    ui["Plugins"] = {
        "SectionHeader.background": P("panelRaised"),
        "Button": {"installFillForeground": P("whale"), "installFillBackground": P("ok"),
                   "installBorderColor": P("ok"), "installForeground": P("ok"),
                   "updateBackground": P("sea"), "updateBorderColor": P("sea"),
                   "updateForeground": P("whale")},
        "tagForeground": P("inkSoft"), "tagBackground": P("panelRaised"),
        "paidTagBackground": P("btnBg"), "trialTagBackground": P("diffIns"),
        "eapTagBackground": P("diffDel"),
    }
    ui["Popup"] = {
        "background": P("panel"), "foreground": P("ink"),
        "borderWidth": 1, "paintBorder": True, "borderColor": P("line"),
        "inactiveBorderColor": P("lineSoft"),
        "Advertiser": {"foreground": P("inkSoft"), "background": P("panelRaised"),
                       "borderColor": P("line"), "fontSizeOffset": -1},
        "Header": {"activeBackground": P("panelRaised"), "inactiveBackground": P("panel"),
                   "inactiveForeground": P("inkMuted")},
        "Toolbar": {"background": P("panel"), "borderColor": P("lineSoft")},
    }
    ui["PopupMenu"] = {}
    ui["PopupMenuSeparator"] = {"background": P("lineSoft")}
    ui["ComplexPopup.Header.background"] = P("panelRaised")
    ui["CompletionPopup"] = {
        "background": P("panel"), "foreground": P("inkSoft"),
        "matchForeground": s["keyword"],
        "Advertiser": {"foreground": P("inkMuted"), "background": P("panelRaised")},
    }
    ui["ParameterInfo"] = {"background": P("panelRaised"), "foreground": P("inkSoft"),
                           "currentParameterForeground": P("ink")}
    ui["ProgressBar"] = {
        "progressColor": s["keyword"], "indeterminateStartColor": s["keyword"],
        "indeterminateEndColor": s["type"], "passedColor": P("ok"),
        "passedEndColor": P("seaBright"), "failedColor": P("error"),
        "failedEndColor": P("buoy"), "trackColor": P("lineSoft"),
        "foreground": P("inkMuted"),
    }
    ui["RadioButton"] = {"borderInsets": "4,4,4,4", "iconSize": 24, "iconTextGap": 4}
    ui["ScrollBar"] = {"background": P("panelInset"),
                       "UI": "com.intellij.ui.components.JBScrollBar"}
    ui["ScrollPane"] = {"border": "com.intellij.ide.ui.laf.darcula.ui.DarculaScrollPaneBorder"}
    ui["SearchEverywhere"] = {
        "List.settingsBackground": P("inkMuted"),
        "Tab": {"selectedBackground": P("selBg"), "selectedForeground": P("selFg")},
        "Advertiser": {"foreground": P("inkSoft"), "background": P("panelRaised")},
    }
    ui["SearchField"] = {"errorForeground": P("error"), "errorBackground": P("diffDel"),
                        "background": P("panelInset"), "foreground": P("ink")}
    ui["SearchFieldWithExtension"] = {
        "border": "com.intellij.ui.components.DarculaSearchFieldWithExtensionBorder"}
    ui["SearchMatch"] = {"startBackground": P("searchBg"), "endBackground": P("searchBg")}
    ui["SearchOption"] = {"selectedBackground": P("panelRaised"),
                          "selectedHoveredBackground": P("lineSoft"),
                          "selectedPressedBackground": P("lineSoft")}
    ui["Slider"] = {"buttonColor": P("sea"), "buttonBorderColor": P("panel"),
                    "tickColor": P("inkMuted"), "trackColor": P("lineSoft")}
    ui["SpeedSearch"] = {"background": P("panelInset"), "borderColor": P("line"),
                         "errorForeground": P("error")}
    ui["Spinner"] = {"border": "com.intellij.ide.ui.laf.darcula.ui.DarculaSpinnerBorderNew",
                     "minimumSize": "72,28", "background": P("panelInset")}
    ui["StatusBar"] = {
        "background": P("panel"), "borderColor": P("lineSoft"),
        "Widget.foreground": P("inkSoft"), "Widget.hoverForeground": P("ink"),
        "Widget.pressedBackground": P("panelRaised"),
        "Widget": {"foreground": P("inkSoft"), "hoverForeground": P("ink"),
                   "pressedBackground": P("panelRaised")},
        "Breadcrumbs.foreground": P("inkSoft"), "Breadcrumbs.hoverForeground": P("ink"),
        "Breadcrumbs": {"foreground": P("inkSoft"), "hoverForeground": P("ink"),
                        "chevronInset": 0},
        "LightEditBackground": P("panelRaised"),
    }
    ui["TabbedPane"] = {
        "tabHeight": 40, "tabSelectionArc": 4, "hoverColor": P("panelRaised"),
        "contentAreaColor": P("panelInset"), "focusColor": P("panelRaised"),
        "underlineColor": s["keyword"], "selectedLabelShift": 0,
    }
    ui["Table"] = {"background": P("panel"), "foreground": P("ink"),
                   "gridColor": P("line"), "stripeColor": P("panelInset"), "rowHeight": 24}
    ui["TableHeader"] = {"background": P("panelRaised"), "foreground": P("inkSoft"),
                         "bottomSeparatorColor": P("line"), "separatorColor": P("line")}
    ui["Tag.background"] = P("panelRaised")
    ui["List.rowHeight"] = 24
    ui["Table.rowHeight"] = 24
    ui["Tree.rowHeight"] = 24
    ui["TextField"] = {
        "background": P("panelInset"), "foreground": P("ink"),
        "border": "com.intellij.ide.ui.laf.darcula.ui.DarculaTextBorderNew",
        "disabledBackground": P("disabledBg"), "minimumSize": "49,28",
    }
    ui["TextArea"] = {"background": P("panelInset"), "foreground": P("ink")}
    ui["FormattedTextField"] = {"background": P("panelInset"), "foreground": P("ink")}
    ui["ToolBar.separatorColor"] = P("lineSoft")
    ui["ToolTip"] = {"background": P("panelRaised"), "borderColor": P("line"),
                     "foreground": P("ink"), "infoForeground": P("inkSoft"),
                     "shortcutForeground": P("inkSoft")}
    ui["HelpTooltip"] = {"verticalGap": 6}
    ui["GotItTooltip"] = {
        "background": P("sea"), "borderColor": P("sea"),
        "foreground": P("whale"), "stepForeground": P("whale"),
        "secondaryActionForeground": P("whale"), "Header.foreground": P("whale"),
        "shortcutForeground": P("whale"), "shortcutBackground": P("panelRaised"),
        "codeForeground": P("whale"), "codeBackground": P("sea"),
        "codeBorderColor": P("whale"), "linkForeground": P("whale"),
        "linkUnderlineHoveredColor": P("whale"), "linkUnderlineDefaultColor": P("whale"),
        "imageBorderColor": P("line"), "animationBackground": P("panelInset"),
        "iconFillColor": P("sea"), "iconBorderColor": P("whale"),
        "Button": {"foreground": P("whale"), "startBackground": P("sea"),
                   "endBackground": P("sea"), "startBorderColor": P("whale"),
                   "endBorderColor": P("whale"), "contrastBackground": P("panelRaised")},
    }
    ui["ValidationTooltip"] = {
        "errorBackground": P("diffDel"), "errorBorderColor": P("error"),
        "errorForeground": P("ink"),
        "warningBackground": P("panelInset"), "warningBorderColor": P("warn"),
        "warningForeground": P("ink"),
    }
    ui["ToolWindow"] = {
        "background": P("panel"), "foreground": P("ink"),
        "Header": {"background": P("panelRaised"), "inactiveBackground": P("panel"),
                   "font.size.offset": 0},
        "HeaderTab": {"hoverInactiveBackground": P("panelRaised"),
                      "selectedBackground": P("panelRaised"),
                      "selectedInactiveBackground": P("panel")},
        "HeaderCloseButton.background": P("panelRaised"),
        "Button": {"foreground": P("inkSoft"), "selectedForeground": P("btnFg"),
                   "selectedBackground": P("btnBg"),
                   "DragAndDrop": {"stripeBackground": P("panel"),
                                   "buttonDropBackground": P("panelRaised"),
                                   "buttonDropBorderColor": P("brass"),
                                   "buttonFloatingBackground": P("panelRaised")}},
        "Stripe": {"separatorColor": P("lineSoft"),
                   "DragAndDrop": {"separatorColor": P("brass")}},
        "DragAndDrop": {"areaBackground": P("panelRaised")},
    }
    ui["SidePanel.background"] = P("panel")
    ui["MainToolbar"] = {
        "background": P("panel"), "foreground": P("ink"), "separatorColor": P("lineSoft"),
        "Icon": {"background": P("panel"), "hoverBackground": P("panelRaised"),
                 "pressedBackground": P("lineSoft"), "insets": "5,5,5,5"},
        "Dropdown": {"background": P("panel"), "hoverBackground": P("panelRaised"),
                     "pressedBackground": P("panelRaised"), "maxWidth": 350,
                     "transparentHoverBackground": P("panelRaised")},
        "Button": {"foreground": P("inkSoft")},
    }
    ui["TitlePane"] = {"Button": {"preferredSize": "40,40", "preferredSize.compact": "40,30",
                                  "hoverBackground": P("panelRaised")}}
    ui["TitlePane.Button.hoverBackground"] = P("panelRaised")
    ui["Window.undecorated.border"] = "1,1,1,1," + P("line")
    ui["Window.border"] = P("line")
    ui["Tree"] = {
        "background": P("panel"), "foreground": P("ink"), "rowHeight": 24,
        "hash": P("line"), "border": "4,12,4,12",
        "selectionBackground": P("selBg"), "selectionForeground": P("selFg"),
        "modifiedItemForeground": P("seaBright" if d else "sea"),
    }
    ui["VersionControl"] = {
        "background": P("panel"), "foreground": P("ink"),
        "Log": {"Commit": {"currentBranchBackground": P("panelRaised"),
                           "unmatchedForeground": P("inkMuted"),
                           "hoveredBackground": P("panelRaised"),
                           "Reference.foreground": P("inkMuted")},
                "Graph": {"saturation": 0.7, "brightness": 0.7}},
        "FileHistory.Commit.selectedBranchBackground": P("panelRaised"),
        "MarkerPopup": {"borderColor": P("line")},
        "GitLog": {"headIconColor": P("brass"), "localBranchIconColor": P("sea"),
                   "otherIconColor": P("inkMuted"), "remoteBranchIconColor": P("chart"),
                   "tagIconColor": P("bone")},
        "Merge.Status.NoConflicts.foreground": P("ok"),
        "HgLog.bookmarkIconColor": P("chart"),
        "HgLog.branchIconColor": P("ok"), "HgLog.closedBranchIconColor": P("error"),
        "HgLog.headIconColor": P("brass"), "HgLog.localTagIconColor": P("sea"),
        "HgLog.mqTagIconColor": P("chart"), "HgLog.tagIconColor": P("inkMuted"),
        "HgLog.tipIconColor": P("brassBright"),
    }
    ui["CombinedDiff"] = {"BlockBorder": {"selectedActiveColor": P("sea"),
                                          "selectedInactiveColor": P("line")}}
    ui["EditorPane.splitBorder"] = P("lineSoft")
    ui["WelcomeScreen"] = {"background": P("panel"), "Details.background": P("panelInset"),
                           "SidePanel.background": P("panel"),
                           "Projects.actions.selectionBackground": P("sea"),
                           "Projects.actions.selectionBorderColor": P("sea"),
                           "Projects.actions.background": P("panelRaised")}
    ui["WelcomeScreen.Details.background"] = P("panelInset")
    ui["TipOfTheDay"] = {"Image.borderColor": P("line")}
    ui["Lesson"] = {"shortcutBackground": P("panelRaised")}
    ui["Tooltip.Learning"] = {
        "background": P("sea"), "borderColor": P("sea"), "spanBackground": P("panelRaised"),
        "spanForeground": P("ink"), "foreground": P("whale"), "stepNumberForeground": P("whale"),
        "secondaryActionForeground": P("whale"), "codeBorderColor": P("whale"),
        "linkForeground": P("whale"), "linkUnderlineHoveredColor": P("whale"),
        "linkUnderlineDefaultColor": P("whale"), "iconFillColor": P("sea"),
        "iconBorderColor": P("whale"), "Header.foreground": P("whale"),
    }
    ui["RecentProject"] = {
        f"Color{i}": {"MainToolbarGradientStart": g, "Avatar": {"Start": a, "End": b}}
        for i, (g, a, b) in enumerate([
            (P("sea"), P("seaBright"), P("chart")), (P("brassDeep"), P("brass"), P("brassBright")),
            (P("ok"), P("sea"), P("ok")), (P("chart"), P("chart"), P("seaBright")),
            (P("buoy"), P("buoy"), P("brass")), (P("line"), P("inkMuted"), P("inkSoft")),
        ], start=1)
    }
    ui["RunWidget"] = {"background": P("panel"), "foreground": P("ink")}
    ui["CodeWithMe"] = {"Avatar.foreground": P("whale")}
    ui["CodeWithMe.Avatar.foreground"] = P("whale")
    ui["PackageSearch"] = {"background": P("panel")}
    ui["Profiler"] = {"background": P("panel")}
    ui["FlameGraph"] = {"background": P("panel")}
    ui["FlameGraph.Tooltip"] = {"background": P("panelRaised")}
    ui["LineProfiler"] = {"background": P("panel")}
    ui["PresentationAssistant"] = {"background": P("panelRaised"), "foreground": P("ink")}
    ui["HelpBrowser"] = {"background": P("panel")}
    ui["DataSummary.Chart.barColor"] = P("sea")
    ui["DataSummary.Chart.background"] = P("panel")
    ui["ManagedIdeBadgeBorder"] = P("line")
    ui["ManagedIdeBadgeBackground"] = P("panelRaised")
    ui["ManagedIdeBadgeBackgroundHover"] = P("lineSoft")
    ui["ManagedIdeMenuItemHover"] = P("panelRaised")
    ui["InlineBanner.hoverBackground"] = P("panelRaised")
    ui["InlineBanner.pressedBackground"] = P("lineSoft")
    ui["LicenseDialog"] = {"background": P("panel")}
    ui["MainWindow.Tab"] = {"background": P("panel"), "foreground": P("ink")}
    ui["MainWindow.FullScreeControl.Background"] = P("panel")
    ui["Toolbar.Floating.background"] = P("panelRaised")
    ui["NavBar.borderColor"] = P("lineSoft")
    ui["NavBar.Breadcrumbs.itemInsets.compact"] = "1,0,1,4"
    ui["ToggleButton"] = {"background": P("panelRaised"), "foreground": P("ink")}
    ui["OptionButton"] = {"background": P("panelRaised")}
    ui["Panel.mouseShortcutBackground"] = P("panelRaised")
    ui["UnattendedHostStatus"] = {"background": P("panel")}
    ui["Review"] = {"Branch": {"Background": P("panelRaised"), "Background.Hover": P("lineSoft")},
                    "State": {"Background": P("panelRaised"), "Foreground": P("inkSoft")},
                    "ChatItem": {"Hover": P("panelRaised")}}
    # legacy flat keys (old UI / UIManager table)
    ui["control"] = P("panelRaised"); ui["controlText"] = P("ink")
    ui["text"] = P("panelInset"); ui["textText"] = P("ink"); ui["textInactiveText"] = P("inkMuted")
    ui["window"] = P("panel"); ui["infoText"] = P("ink")
    ui["activeCaption"] = P("panelRaised"); ui["inactiveCaption"] = P("panel")
    ui["grayFilter"] = P("disabledFg"); ui["text.grayFilter"] = P("disabledFg")
    ui["Borders"] = {"color": P("line"), "ContrastBorderColor": P("line")}
    ui["Separator"] = {"background": P("lineSoft"), "foreground": P("lineSoft")}
    ui["SplitPane"] = {"background": P("panelInset"), "foreground": P("lineSoft")}
    ui["InternalFrame"] = {"background": P("panel")}
    ui["OptionPane"] = {"background": P("panel"), "foreground": P("ink")}
    ui["FileView.fileIcon"] = P("inkSoft")
    ui["Focus.color"] = P("brass")
    ui["ActionsList"] = {"background": P("panel"), "foreground": P("ink")}
    ui["FindPopup"] = {"background": P("panel")}
    ui["ScreenView"] = {"background": P("panelInset")}
    ui["NewClass"] = {"background": P("panel")}
    ui["Disclaimer"] = {"background": P("panel")}
    return ui

def build_colors(p):
    c = {}
    names = ["abyss", "editor", "gutter", "panel", "panelRaised", "panelInset", "line",
             "lineSoft", "ink", "inkSoft", "inkMuted", "bone", "whale", "brass",
             "brassBright", "brassDeep", "lantern", "sea", "seaBright", "chart",
             "buoy", "error", "warn", "info", "ok", "selBg", "selFg", "caret",
             "caretRow", "lineNum", "indent", "whitespace", "btnBg", "btnFg",
             "disabledBg", "disabledFg", "diffIns", "diffDel", "diffMod", "diffConf"]
    for n in names:
        c[n[0].upper() + n[1:]] = p[n]
    c["Accent"] = p["btnBg"]; c["AccentForeground"] = p["btnFg"]
    c["EditorBackground"] = p["editor"]; c["GutterBackground"] = p["gutter"]
    c["SelectionBackground"] = p["selBg"]; c["SelectionForeground"] = p["selFg"]
    for prefix, key, count in [
        ("Gray", "ramp_gray", 14), ("Blue", "ramp_blue", 11), ("Green", "ramp_green", 12),
        ("Yellow", "ramp_yellow", 11), ("Red", "ramp_red", 12), ("Orange", "ramp_orange", 11),
        ("Purple", "ramp_purple", 12), ("Teal", "ramp_teal", 12),
    ]:
        for i, v in ramp(p[key][0], p[key][1], count).items():
            c[f"{prefix}{i}"] = v
    return c

def build_icons(p):
    d = p["dark"]
    sel_fg = p["btnFg"]
    return {
        "ColorPalette": {
            "Checkbox.Background.Default": p["panelRaised"],
            "Checkbox.Border.Default": p["inkMuted"],
            "Checkbox.Foreground.Selected": sel_fg,
            "Checkbox.Background.Selected": p["btnBg"],
            "Checkbox.Border.Selected": p["btnBg"],
            "Checkbox.Focus.Wide": p["brass"],
            "Checkbox.Foreground.Disabled": p["disabledFg"],
            "Checkbox.Background.Disabled": p["disabledBg"],
            "Checkbox.Border.Disabled": p["lineSoft"],
            "Actions.Grey": p["inkSoft"],
            "Actions.Red": p["error"],
            "Actions.Yellow": p["brass"],
            "Actions.Green": p["ok"],
            "Actions.Blue": p["chart"],
            "Actions.GreyInline.Dark": p["inkSoft"],
            "Objects.Grey": p["inkSoft"],
            "Objects.RedStatus": p["error"],
            "Objects.Red": p["buoy"],
            "Objects.Pink": p["syntax"]["preproc"],
            "Objects.Yellow": p["brass"],
            "Objects.Green": p["ok"],
            "Objects.Blue": p["chart"],
            "Objects.Purple": p["syntax"]["param"],
            "Objects.BlackText": p["ink"],
            "Objects.YellowDark": p["brassDeep"],
            "Objects.GreenAndroid": p["ok"],
            "Checkbox.Background.Default.Dark": p["panelRaised"],
            "Checkbox.Border.Default.Dark": p["inkMuted"],
            "Checkbox.Foreground.Selected.Dark": sel_fg,
            "Checkbox.Focus.Wide.Dark": p["brassBright"],
            "Checkbox.Focus.Thin.Default.Dark": p["brassBright"],
            "Checkbox.Focus.Thin.Selected.Dark": p["brassBright"],
            "Checkbox.Background.Disabled.Dark": p["disabledBg"],
            "Checkbox.Border.Disabled.Dark": p["lineSoft"],
            "Checkbox.Foreground.Disabled.Dark": p["disabledFg"],
        }
    }

def build_theme(p):
    t = {
        "name": p["name"],
        "dark": p["dark"],
        "author": "Will Craig",
        "parentTheme": p["parent"],
        "editorScheme": p["name"],
        "colors": build_colors(p),
        "ui": build_ui(p),
        "icons": build_icons(p),
        "iconColorsOnSelection": {
            "#5e5e5e": p["inkMuted"], "#c75450": p["error"], "#6e6e6e": p["inkSoft"],
            "#f26522b3": p["buoy"], "#f2652299": p["buoy"],
            "#62b54399": p["ok"], "#f98b9e99": p["syntax"]["preproc"],
            "#f4af3d99": p["brass"], "#b99bf899": p["syntax"]["param"],
            "#9aa7b0cc": p["chart"], "#9aa7b099": p["chart"],
            "#40b6e099": p["sea"], "#40b6e0b3": p["sea"],
        },
    }
    if p["bg_image"]:
        t["background"] = {"image": p["bg_image"], "fill": "PLAIN", "anchor": "CENTER",
                           "transparency": p["editor_transparency"]}
    if p["frame_image"]:
        t["emptyFrameBackground"] = {"image": p["frame_image"], "fill": "SCALE",
                                     "anchor": "CENTER", "transparency": p["frame_transparency"]}
    return t

# ---------------------------------------------------------------- editor ----
PLAIN, BOLD, ITALIC, BOLDITALIC = "0", "1", "2", "3"
LINE, WAVE, STRIKE, BOLDLINE, DOTTED = "1", "2", "3", "4", "5"

def style(fg=None, font=PLAIN, bg=None, eff=None, eff_type=None):
    return dict(fg=fg, font=font, bg=bg, eff=eff, eff_type=eff_type)

def build_attributes(p):
    s, d = p["syntax"], p["dark"]
    text, kw, stg, num = s["text"], s["keyword"], s["string"], s["number"]
    com, doc, typ, iface = s["comment"], s["doc"], s["type"], s["iface"]
    fun, par, fld, sta = s["func"], s["param"], s["field"], s["static"]
    con, ann, enm = s["constant"], s["annotation"], s["enum"]
    op, pun, pro = s["operator"], s["punct"], s["property"]
    pre, tag, atn = s["preproc"], s["tag"], s["attrName"]

    A = {}
    def put(names, st):
        for n in names:
            A[n] = st

    put(["TEXT"], style(text))
    put(["KEYWORD", "DEFAULT_KEYWORD", "CONTROL_KEYWORD", "JAVA_KEYWORD",
         "KOTLIN_KEYWORD", "PY_KEYWORD", "JS_KEYWORD", "TS_KEYWORD", "RUST_KEYWORD",
         "GO_KEYWORD", "SQL_KEYWORD", "YAML_KEYWORD", "keyword"], style(kw, BOLD))
    put(["NUMBER", "JAVA_NUMBER", "PY_NUMBER", "JS_NUMBER", "SQL_NUMBER",
         "JSON_NUMBER_VALUE", "JSON.NUMBER_VALUE", "number",
         "OCTAL_NUMBER", "INTEGER_LITERAL", "FLOAT_LITERAL"], style(num))
    put(["STRING", "JAVA_STRING", "PY_STRING", "JS_STRING", "SQL_STRING",
         "JSON_STRING_VALUE", "JSON.STRING_VALUE", "YAML_SCALAR_VALUE",
         "string", "SCALAR_VALUE"], style(stg))
    put(["CHAR", "CHAR_LITERAL", "CHARACTER_LITERAL", "JAVA_CHAR"], style(stg, ITALIC))
    put(["LINE_COMMENT", "BLOCK_COMMENT", "JAVA_LINE_COMMENT", "PY_COMMENT",
         "JS_LINE_COMMENT", "SQL_COMMENT", "XML_COMMENT", "HTML_COMMENT",
         "YAML_COMMENT", "comment"], style(com, ITALIC))
    put(["DOC_COMMENT", "DOC_COMMENT_LINE", "JAVA_DOC_COMMENT", "PY_DOCSTRING",
         "JS_DOC_COMMENT", "docComment"], style(doc, ITALIC))
    put(["CLASS_NAME", "JAVA_CLASS_NAME", "JS_CLASS_NAME", "PY_CLASS_NAME",
         "CLASS_REFERENCE", "JAVA_CLASS_REFERENCE", "TYPE_NAME",
         "className"], style(typ, BOLD))
    put(["INTERFACE_NAME", "JAVA_INTERFACE_NAME", "INTERFACE_REFERENCE"], style(iface, BOLD))
    put(["ENUM_NAME", "JAVA_ENUM_NAME", "ENUM_CONSTANT", "enumConstant"], style(enm, BOLD))
    put(["ANNOTATION_NAME", "JAVA_ANNOTATION_NAME", "ANNOTATION",
         "annotationName"], style(ann, ITALIC))
    put(["FUNCTION_NAME", "METHOD_NAME", "FUNCTION_DECLARATION", "METHOD_DECLARATION",
         "JAVA_METHOD_NAME", "PY_FUNCTION_NAME", "PY_METHOD_NAME", "JS_FUNCTION_NAME",
         "GO_FUNCTION_NAME", "RUST_FUNCTION_NAME", "SQL_FUNCTION",
         "functionName", "methodName"], style(fun))
    put(["PARAMETER", "PARAMETER_NAME", "JAVA_PARAMETER", "PY_PARAMETER",
         "JS_PARAMETER", "parameter"], style(par, ITALIC))
    put(["LOCAL_VARIABLE", "JAVA_LOCAL_VARIABLE", "PY_LOCAL_VARIABLE",
         "JS_LOCAL_VARIABLE", "localVariable", "VARIABLE"], style(s.get("local", text)))
    put(["INSTANCE_FIELD", "JAVA_INSTANCE_FIELD", "FIELD", "JAVA_FIELD", "FIELD_NAME", "JAVA_FIELD_NAME", "instanceField"], style(fld))
    put(["STATIC_FIELD", "JAVA_STATIC_FIELD", "GLOBAL_VARIABLE", "staticField"], style(sta, BOLD))
    put(["CONSTANT", "JAVA_CONSTANT", "PY_CONSTANT", "constant"], style(con, BOLD))
    put(["TYPE_PARAMETER", "TYPE_PARAMETER_NAME", "JAVA_TYPE_PARAMETER"], style(typ, ITALIC))
    put(["OPERATION_SIGN", "OPERATION_SIGN_ATTRIBUTES", "OPERATOR", "SQL_OPERATOR",
         "ARROW_ATTRIBUTES"], style(op))
    # rainbow brackets: curly = coral, square = cyan, round = violet
    _pfx = ["", "JAVA_", "KOTLIN_", "PY_", "JS_", "TS_", "RUST_", "GO_", "SQL_", "YAML_"]
    put([x + "BRACES_ATTRIBUTES" for x in _pfx], style(kw))
    put([x + "BRACKETS_ATTRIBUTES" for x in _pfx], style(typ))
    put([x + "PARENTHESIS_ATTRIBUTES" for x in _pfx], style(fun))
    put(["COMMA_ATTRIBUTES", "SEMICOLON_ATTRIBUTES", "COLON_ATTRIBUTES"], style(pun))
    put(["DOT_ATTRIBUTES"], style(op))
    put(["PROPERTY", "PROPERTIES_KEY", "KEY_VALUE_PAIR",
         "JSON_KEY_NAME", "JSON.KEY_NAME", "YAML_SCALAR_KEY", "property"], style(pro))
    put(["PROPERTIES_VALUE", "PROPERTY_VALUE"], style(stg))
    put(["PREPROCESSOR", "PREPROCESSOR_DIRECTIVE", "preprocessor"], style(pre, BOLD))
    put(["REGEXP", "REGULAR_EXPRESSION", "regexp"], style(num))
    put(["TAG_NAME", "XML_TAG_NAME", "HTML_TAG_NAME", "XML_CUSTOM_TAG_NAME",
         "HTML_CUSTOM_TAG_NAME", "tagName"], style(tag, BOLD))
    put(["ATTRIBUTE_NAME", "XML_ATTRIBUTE_NAME", "HTML_ATTRIBUTE_NAME",
         "attributeName"], style(atn))
    put(["ATTRIBUTE_VALUE", "XML_ATTRIBUTE_VALUE", "HTML_ATTRIBUTE_VALUE",
         "attributeValue"], style(stg))
    put(["ENTITY_REFERENCE", "XML_ENTITY_REFERENCE", "HTML_ENTITY_REFERENCE"], style(pre))
    put(["DOCTYPE", "XML_DOCTYPE"], style(com, ITALIC))
    put(["SQL_TABLE", "SQL_COLUMN", "SQL_TYPE", "SQL_VARIABLE"], style(fld))
    put(["YAML_ANCHOR", "YAML_TAG", "YAML_REFERENCE", "YAML_ALIAS"], style(pre))
    put(["YAML_KEY_VALUE_SIGN"], style(op, BOLD))
    put(["ANCHOR_REFERENCE"], style(pro, ITALIC))
    put(["SELF_PARAMETER", "PY_SELF_PARAMETER"], style(par, BOLDITALIC))
    put(["BUILTIN_FUNCTION", "PY_BUILTIN_FUNCTION", "PY_BUILTIN_TYPE"], style(fun, ITALIC))
    put(["DECORATOR", "PY_DECORATOR"], style(ann, BOLD))
    put(["EXCEPTION_NAME", "PY_EXCEPTION"], style(enm))
    put(["MACRO", "RUST_MACRO", "GO_BUILTIN"], style(pre, BOLD))
    put(["LIFETIME", "RUST_LIFETIME"], style(ann, ITALIC))
    put(["STRUCT_NAME", "RUST_STRUCT_NAME", "RUST_ENUM_NAME"], style(typ, BOLD))
    put(["TRAIT_NAME", "RUST_TRAIT_NAME"], style(iface, BOLD))
    put(["MODULE_NAME", "PACKAGE_NAME"], style(pun))
    put(["NAMESPACE", "GO_PACKAGE"], style(pun, ITALIC))
    put(["LABEL", "GO_LABEL", "JAVA_LABEL"], style(num, ITALIC))
    put(["META_TAG", "HTML_META"], style(pre, ITALIC))

    # Markdown (verified keys from the bundled Markdown overlay)
    put(["MARKDOWN_HEADER"], style(typ, BOLD))
    put(["MARKDOWN_HEADER_BOLD"], style(typ, BOLDITALIC))
    put(["MARKDOWN_BOLD", "MARKDOWN_STRONG"], style(text, BOLD))
    put(["MARKDOWN_ITALIC", "MARKDOWN_EMPH"], style(text, ITALIC))
    put(["MARKDOWN_REFERENCE_LINK", "MARKDOWN_LINK", "MARKDOWN_INLINE_LINK"], style(pro, PLAIN, None, pro, LINE))
    put(["MARKDOWN_CODE", "MARKDOWN_INLINE_CODE"], style(stg, PLAIN, p["panelInset"] if d else p["panel"]))
    put(["MARKDOWN_QUOTE"], style(doc, ITALIC))
    put(["MARKDOWN_LIST_ITEM", "MARKDOWN_SEPARATOR"], style(pun))
    put(["MD_HEADER", "MD_BOLD", "MD_ITALIC", "MD_LINK", "MD_CODE"], style(typ))

    # --- special / diagnostic / search / diff / console --------------------
    A["TODO_DEFAULT_ATTRIBUTES"] = style(p["btnFg"] if not d else "#08131D", BOLD, p["brass"])
    A["INVALID_STRING_ESCAPE"] = style(p["whale"], PLAIN, p["error"])
    A["VALID_STRING_ESCAPE"] = style(num, BOLD)
    A["ERRORS_ATTRIBUTES"] = style(p["error"], PLAIN, None, p["error"], WAVE)
    A["ERROR_ATTRIBUTES"] = A["ERRORS_ATTRIBUTES"]
    A["WARNING_ATTRIBUTES"] = style(p["warn"], PLAIN, None, p["warn"], WAVE)
    A["WARNING_ATTRIBUTES".replace("WARNING", "WEAK_WARNING")] = style(p["brass"], PLAIN, None, p["brass"], DOTTED)
    A["INFORMATION_ATTRIBUTES"] = style(p["info"], PLAIN, None, p["info"], DOTTED)
    A["DEPRECATED_ATTRIBUTES"] = style(p["inkMuted"], PLAIN, None, p["inkMuted"], STRIKE)
    A["SEARCH_RESULT_ATTRIBUTES"] = style(p["searchFg"], PLAIN, p["searchBg"])
    A["TEXT_SEARCH_RESULT_ATTRIBUTES"] = style(p["whale"], PLAIN, p["search2Bg"])
    A["WRITE_SEARCH_RESULT_ATTRIBUTES"] = style(p["searchFg"], PLAIN, p["searchBg"])
    A["IDENTIFIER_UNDER_CARET_ATTRIBUTES"] = style(text, PLAIN, p["caretRow"])
    A["WRITE_IDENTIFIER_UNDER_CARET_ATTRIBUTES"] = style(text, BOLD, p["caretRow"])
    A["MATCHED_BRACE_ATTRIBUTES"] = style(p["whale"], BOLD, p["selBg"])
    A["MATCHED_BRACE_UNDER_CARET_ATTRIBUTES"] = style(text, BOLD, p["caretRow"])
    A["SELECTED_TEXT_ATTRIBUTES"] = style(p["selFg"], PLAIN, p["selBg"])
    A["FOLDED_TEXT_ATTRIBUTES"] = style(p["inkMuted"], ITALIC, p["panelRaised"])
    A["HYPERLINK_ATTRIBUTES"] = style(pro, PLAIN, None, pro, LINE)
    A["REFERENCE_HYPERLINK_COLOR"] = style(pro, PLAIN, None, pro, LINE)
    A["INJECTED_LANGUAGE_FRAGMENT"] = style(text, PLAIN, p["panelInset"])
    A["LIVE_TEMPLATE_ATTRIBUTES"] = style(text, PLAIN, p["diffIns"])
    A["LIVE_TEMPLATE_INACTIVE_SEGMENT"] = style(p["inkMuted"], ITALIC)
    A["LIVE_TEMPLATE_TAG_ATTRIBUTES"] = style(p["btnFg"] if not d else "#08131D", BOLD, p["brass"])
    A["TEMPLATE_VARIABLE_ATTRIBUTES"] = style(typ, BOLD, p["panelRaised"])
    A["DELETED_TEXT_ATTRIBUTES"] = style(p["error"], PLAIN, p["diffDel"], p["error"], STRIKE)
    A["DIFF_DELETED_TEXT_ATTRIBUTES"] = A["DELETED_TEXT_ATTRIBUTES"]
    A["INSERTED_TEXT_ATTRIBUTES"] = style(p["ok"], PLAIN, p["diffIns"])
    A["DIFF_INSERTED_TEXT_ATTRIBUTES"] = A["INSERTED_TEXT_ATTRIBUTES"]
    A["MODIFIED_TEXT_ATTRIBUTES"] = style(p["chart"], PLAIN, p["diffMod"])
    A["CONFLICTED_TEXT_ATTRIBUTES"] = style(p["error"], BOLD, p["diffConf"])
    A["TAB_SELECTED"] = style(p["ink"], BOLD, p["panelRaised"])
    A["TAB_SELECTED_INACTIVE"] = style(p["inkSoft"], PLAIN, p["panel"])
    A["BREADCRUMBS_DEFAULT"] = style(p["inkSoft"])
    A["BREADCRUMBS_HOVERED"] = style(p["ink"], BOLD)
    A["BREADCRUMBS_CURRENT"] = style(kw, BOLD)
    A["BREADCRUMBS_INACTIVE"] = style(p["inkMuted"], ITALIC)
    for bp in ["BREAKPOINT_ATTRIBUTES", "DEBUGGER_BREAKPOINT_ATTRIBUTES",
               "LINE_BREAKPOINT_ATTRIBUTES", "CONDITIONAL_BREAKPOINT_ATTRIBUTES",
               "LOGGED_BREAKPOINT_ATTRIBUTES"]:
        A[bp] = style(p["whale"], PLAIN, p["buoy"])
    A["CURRENT_EXECUTION_LINE_ATTRIBUTES"] = style(text, PLAIN, p["diffMod"])
    A["DEBUGGER_CURRENT_LINE_ATTRIBUTES"] = A["CURRENT_EXECUTION_LINE_ATTRIBUTES"]

    ansi = {
        "BLACK": "#3A4A57" if d else "#44515C", "RED": con, "GREEN": stg,
        "YELLOW": ann, "BLUE": pro, "PURPLE": par, "CYAN": typ,
        "WHITE": text,
    }
    bright = {
        "BLACK": p["inkMuted"], "RED": kw, "GREEN": doc,
        "YELLOW": enm, "BLUE": fld, "PURPLE": fun, "CYAN": tag,
        "WHITE": p["whale"],
    }
    A["CONSOLE_DEFAULT_OUTPUT"] = style(text)
    A["CONSOLE_OUTPUT"] = style(text)
    A["CONSOLE_ERROR_OUTPUT"] = style(p["error"], BOLD)
    A["CONSOLE_SYSTEM_OUTPUT"] = style(p["inkSoft"], ITALIC)
    A["CONSOLE_USER_INPUT"] = style(p["brassBright"] if d else p["brassDeep"], BOLD)
    A["CONSOLE_DEBUG_OUTPUT"] = style(p["inkMuted"], ITALIC)
    for k, v in ansi.items():
        A[f"CONSOLE_{k}_OUTPUT"] = style(v)
    for k, v in bright.items():
        A[f"CONSOLE_BRIGHT_{k}_OUTPUT"] = style(v, BOLD)
    A["CONSOLE_DARKGRAY_OUTPUT"] = style(p["inkMuted"])
    A["CONSOLE_MAGENTA_OUTPUT"] = style(par)
    A["CONSOLE_BRIGHT_MAGENTA_OUTPUT"] = style(par, BOLD)
    return A

def build_scheme_colors(p):
    s = p["syntax"]
    return {
        "BACKGROUND": p["editor"], "CARET_COLOR": p["caret"],
        "CARET_ROW_COLOR": p["caretRow"], "GUTTER_BACKGROUND": p["gutter"],
        "EDITOR_GUTTER_BACKGROUND": p["gutter"],
        "LINE_NUMBERS_COLOR": p["lineNum"],
        "LINE_NUMBER_ON_CARET_ROW_COLOR": p["inkSoft"],
        "RIGHT_MARGIN_COLOR": p["line"], "SELECTION_BACKGROUND": p["selBg"],
        "SELECTION_FOREGROUND": p["selFg"], "WHITESPACES": p["whitespace"],
        "TABS": p["whitespace"], "INDENT_GUIDE": p["indent"],
        "SELECTED_INDENT_GUIDE": p["line"],
        "STRING_CONTENT_INDENT_GUIDE": p["indent"],
        "MATCHED_BRACES_INDENT_GUIDE_COLOR": s["keyword"],
        "VISUAL_INDENT_GUIDE": p["indent"], "SOFT_WRAP_SIGN_COLOR": p["lineNum"],
        "CONSOLE_BACKGROUND_KEY": p["editor"],
        "DIFF_INSERTED": p["diffIns"], "DIFF_DELETED": p["diffDel"],
        "DIFF_MODIFIED": p["diffMod"], "DIFF_CONFLICT": p["diffConf"],
        "DIFF_ABSENT": p["panelInset"],
        "READONLY_BACKGROUND": p["panelInset"],
        "READONLY_FRAGMENT_BACKGROUND": p["panelRaised"],
        "ANNOTATIONS_COLOR": p["inkMuted"],
        "ANNOTATIONS_LAST_COMMIT_COLOR": p["inkSoft"],
        "NOTIFICATION_BACKGROUND": p["panelRaised"],
        "TEARLINE_COLOR": p["line"], "SELECTED_TEARLINE_COLOR": p["brass"],
        "ADDED_LINES_COLOR": p["ok"], "MODIFIED_LINES_COLOR": p["chart"],
        "DELETED_LINES_COLOR": p["error"],
        "WHITESPACES_MODIFIED_LINES_COLOR": p["warn"],
        "BORDER_LINES_COLOR": p["line"],
        "IGNORED_ADDED_LINES_BORDER_COLOR": p["lineSoft"],
        "IGNORED_MODIFIED_LINES_BORDER_COLOR": p["lineSoft"],
        "IGNORED_DELETED_LINES_BORDER_COLOR": p["lineSoft"],
        "CHANGED_LINES_POPUP": p["panelRaised"],
        "FOLDED_TEXT_BORDER_COLOR": p["line"],
        "BREADCRUMBS_BORDER_COLOR": p["line"],
        "TAB_UNDERLINE": s["keyword"], "TAB_UNDERLINE_INACTIVE": p["line"],
        "MODIFIED_TAB_ICON": p["brass"],
        "PREVIEW_BACKGROUND": p["panelInset"],
        "PREVIEW_BORDER_COLOR": p["line"],
        "STICKY_LINES_BACKGROUND": p["panelRaised"],
        "STICKY_LINES_HOVERED_COLOR": p["lineSoft"],
        "STICKY_LINES_BORDER_COLOR": p["line"],
        "DOCUMENTATION_COLOR": p["panelRaised"],
        "ScrollBar.thumbColor": p["sea"],
        "ScrollBar.Mac.thumbColor": p["sea"],
        "VCS_ADDED": p["ok"], "VCS_CHANGED": p["chart"], "VCS_DELETED": p["error"],
        "VCS_IGNORED": p["inkMuted"], "VCS_MODIFIED": p["warn"],
    }

def hx(c):
    return c.lstrip("#").upper()

def write_scheme(p):
    scheme = ET.Element("scheme", {"name": p["name"], "version": "142",
                                   "parent_scheme": p["scheme_parent"]})
    cols = ET.SubElement(scheme, "colors")
    for k, v in build_scheme_colors(p).items():
        ET.SubElement(cols, "option", {"name": k, "value": hx(v)})
    attrs = ET.SubElement(scheme, "attributes")
    for name, st in build_attributes(p).items():
        opt = ET.SubElement(attrs, "option", {"name": name})
        val = ET.SubElement(opt, "value")
        if st["fg"]:
            ET.SubElement(val, "option", {"name": "FOREGROUND", "value": hx(st["fg"])})
        if st["bg"]:
            ET.SubElement(val, "option", {"name": "BACKGROUND", "value": hx(st["bg"])})
        if st["font"] != PLAIN:
            ET.SubElement(val, "option", {"name": "FONT_TYPE", "value": st["font"]})
        if st["eff"]:
            ET.SubElement(val, "option", {"name": "EFFECT_COLOR", "value": hx(st["eff"])})
            ET.SubElement(val, "option", {"name": "EFFECT_TYPE", "value": st["eff_type"]})
    tree = ET.ElementTree(scheme)
    ET.indent(tree, space="  ")
    out = RES / "colors" / f"{p['file']}.xml"
    tree.write(out, encoding="UTF-8", xml_declaration=True)
    return out

def check(p):
    s = p["syntax"]
    pairs = [("ink/editor", p["ink"], p["editor"]), ("inkSoft/panel", p["inkSoft"], p["panel"]),
             ("inkMuted/panel(disabled)", p["inkMuted"], p["panel"]),
             ("lineNum/gutter", p["lineNum"], p["gutter"]),
             ("selection", p["selFg"], p["selBg"]), ("btnFg/btnBg", p["btnFg"], p["btnBg"])]
    for k, v in s.items():
        pairs.append((f"syntax.{k}", v, p["editor"]))
    print(f"\n== {p['name']} (dark={p['dark']}) ==")
    worst = []
    for label, fg, bg in pairs:
        r = contrast(fg, bg)
        worst.append((r, label))
        flag = "" if r >= 4.5 else ("  <-- LOW (<4.5)" if r >= 3.0 else "  <-- FAIL (<3.0)")
        if r < 4.5:
            print(f"  {label:32s} {fg} on {bg}  {r:.2f}{flag}")
    worst.sort()
    print("  worst:", ", ".join(f"{l}={r:.2f}" for r, l in worst[:5]))
    print("  ink/editor = {:.2f}".format(contrast(p["ink"], p["editor"])))

def main():
    for p in THEMES:
        check(p)
        theme = build_theme(p)
        out = RES / "themes" / f"{p['file']}.theme.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(theme, indent=2) + "\n")
        print("wrote", out.relative_to(ROOT))
        sfile = write_scheme(p)
        print("wrote", sfile.relative_to(ROOT))

if __name__ == "__main__":
    main()
