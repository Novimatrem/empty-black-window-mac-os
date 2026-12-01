import ctypes
from ctypes import CFUNCTYPE, c_bool, c_char_p, c_double, c_ulong, c_uint16, c_void_p

objc = ctypes.CDLL("/usr/lib/libobjc.A.dylib")
ctypes.CDLL("/System/Library/Frameworks/AppKit.framework/AppKit")


class NSRect(ctypes.Structure):
    _fields_ = [
        ("x", c_double),
        ("y", c_double),
        ("w", c_double),
        ("h", c_double),
    ]


objc.objc_getClass.argtypes = [c_char_p]
objc.objc_getClass.restype = c_void_p

objc.sel_registerName.argtypes = [c_char_p]
objc.sel_registerName.restype = c_void_p

msg_send_addr = ctypes.cast(objc.objc_msgSend, c_void_p).value

send_0 = CFUNCTYPE(c_void_p, c_void_p, c_void_p)(msg_send_addr)
send_1_long = CFUNCTYPE(c_void_p, c_void_p, c_void_p, c_ulong)(msg_send_addr)
send_1_bool = CFUNCTYPE(c_void_p, c_void_p, c_void_p, c_bool)(msg_send_addr)
send_1_ptr = CFUNCTYPE(c_void_p, c_void_p, c_void_p, c_void_p)(msg_send_addr)
send_2_ptr = CFUNCTYPE(c_void_p, c_void_p, c_void_p, c_void_p, c_void_p)(msg_send_addr)
send_init_u16 = CFUNCTYPE(
    c_void_p, c_void_p, c_void_p, ctypes.POINTER(c_uint16), c_ulong
)(msg_send_addr)
send_init_win = CFUNCTYPE(
    c_void_p, c_void_p, c_void_p, NSRect, c_ulong, c_ulong, c_bool
)(msg_send_addr)


def cls(name: str) -> c_void_p:
    return objc.objc_getClass(name.encode("utf-8"))


def sel(name: str) -> c_void_p:
    return objc.sel_registerName(name.encode("utf-8"))


# Keep created NSString objects in a list so ARC/autorelease doesn't drop them
_nsstrings: list[c_void_p] = []


def nsstr(text: str) -> c_void_p:
    encoded = text.encode("utf-16-le")
    count = len(encoded) // 2
    buf = (c_uint16 * max(count, 1))()
    if count > 0:
        ctypes.memmove(buf, encoded, len(encoded))
    s = send_init_u16(
        send_0(cls("NSString"), sel("alloc")),
        sel("initWithCharacters:length:"),
        buf,
        count,
    )
    _nsstrings.append(s)
    return s


def main() -> None:
    main_bundle = send_0(cls("NSBundle"), sel("mainBundle"))
    info_dict = send_0(main_bundle, sel("infoDictionary"))
    if info_dict:
        send_2_ptr(info_dict, sel("setObject:forKey:"), nsstr(" "), nsstr("CFBundleName"))
        send_2_ptr(info_dict, sel("setObject:forKey:"), nsstr(" "), nsstr("CFBundleDisplayName"))

    app = send_0(cls("NSApplication"), sel("sharedApplication"))
    send_1_long(app, sel("setActivationPolicy:"), 0)

    menubar = send_0(send_0(cls("NSMenu"), sel("alloc")), sel("init"))
    app_menu_item = send_0(send_0(cls("NSMenuItem"), sel("alloc")), sel("init"))
    send_1_ptr(menubar, sel("addItem:"), app_menu_item)
    app_menu = send_0(
        send_1_ptr(send_0(cls("NSMenu"), sel("alloc")), sel("initWithTitle:"), nsstr(" ")),
        sel("self"),
    )
    send_1_ptr(app_menu_item, sel("setSubmenu:"), app_menu)
    send_1_ptr(app, sel("setMainMenu:"), menubar)

    # Titled (1) | Closable (2) | Miniaturizable (4) | Resizable (8) = 15
    style_mask = 15
    backing_buffered = 2
    rect = NSRect(200.0, 200.0, 800.0, 600.0)

    win = send_0(cls("NSWindow"), sel("alloc"))
    win = send_init_win(
        win,
        sel("initWithContentRect:styleMask:backing:defer:"),
        rect,
        style_mask,
        backing_buffered,
        False,
    )

    dark_aqua = send_1_ptr(
        cls("NSAppearance"),
        sel("appearanceNamed:"),
        nsstr("NSAppearanceNameDarkAqua"),
    )
    send_1_ptr(win, sel("setAppearance:"), dark_aqua)

    black = send_0(cls("NSColor"), sel("blackColor"))
    send_1_ptr(win, sel("setBackgroundColor:"), black)
    send_1_bool(win, sel("setOpaque:"), True)

    send_1_ptr(win, sel("setTitle:"), nsstr(" "))
    send_1_long(win, sel("setTitleVisibility:"), 1)
    send_1_bool(win, sel("setTitlebarAppearsTransparent:"), True)

    send_1_ptr(win, sel("makeKeyAndOrderFront:"), None)
    send_1_bool(app, sel("activateIgnoringOtherApps:"), True)
    send_0(app, sel("run"))


if __name__ == "__main__":
    main()