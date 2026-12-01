"""Read only: publish the active Impress poll shape over stdout as JSON."""
import json
import sys
import time
import threading
from urllib.parse import urlsplit
import uno


def poll_state(desktop):
    docs = desktop.getComponents().createEnumeration()
    while docs.hasMoreElements():
        doc = docs.nextElement()
        if not doc.supportsService('com.sun.star.presentation.PresentationDocument'):
            continue
        pres = doc.getPresentation()
        if not pres.isRunning():
            continue
        controller = pres.getController()
        if controller is None:
            continue
        idx = controller.getCurrentSlideIndex()
        if idx < 0:
            continue
        state = {'Slide': idx + 1}
        if not pres.getPropertyValue('IsFullScreen'):
            return state
        page = controller.getCurrentSlide()
        if page is None:
            return state
        for i in range(page.getCount()):
            shape = page.getByIndex(i)
            if not shape.getPropertySetInfo().hasPropertyByName('Name'):
                continue
            name = shape.getPropertyValue('Name')
            if not name.startswith('DirectPoll:'):
                continue
            url = name[len('DirectPoll:'):].strip()
            try:
                parsed = urlsplit(url)
                if (parsed.scheme != 'https' or parsed.netloc.lower() != 'directpoll.com'
                        or parsed.path != '/r' or not parsed.query or any(c.isspace() for c in url)):
                    continue
            except ValueError:
                continue
            pos, size = shape.getPosition(), shape.getSize()
            state.update(Url=url, Display=int(pres.getPropertyValue('Display')),
                         PageWidth=int(page.getPropertyValue('Width')),
                         PageHeight=int(page.getPropertyValue('Height')),
                         X=pos.X, Y=pos.Y, Width=size.Width, Height=size.Height)
            break
        return state
    return {'Slide': 0}


def office_empty(desktop):
    # Both checks must succeed. Never request termination if a frame or
    # a document (including a hidden document) is still present.
    return (desktop.getFrames().getCount() == 0
            and not desktop.getComponents().createEnumeration().hasMoreElements())


def main():
    pipe = sys.argv[1]
    stop = threading.Event()
    def read_stop():
        # EOF also means the companion has closed.
        sys.stdin.readline()
        stop.set()
    threading.Thread(target=read_stop, daemon=True).start()
    ctx = uno.getComponentContext()
    resolver = ctx.ServiceManager.createInstanceWithContext('com.sun.star.bridge.UnoUrlResolver', ctx)
    factory = ctx.ServiceManager.createInstanceWithContext('com.sun.star.bridge.BridgeFactory', ctx)
    desktop = remote = None
    seen_window = False
    empty_since = None
    shutdown_attempted = False
    def emit(state):
        print(json.dumps(state), flush=True)
    try:
        for _ in range(120):
            if stop.is_set():
                return 0
            try:
                remote = resolver.resolve('uno:pipe,name=' + pipe + ';urp;StarOffice.ComponentContext')
                break
            except Exception:
                stop.wait(.25)
        else:
            emit({'Slide': -1, 'Error': 'Could not connect to LibreOffice.'})
            return 1
        desktop = remote.ServiceManager.createInstanceWithContext('com.sun.star.frame.Desktop', remote)
        while True:
            try:
                empty = office_empty(desktop)
                if not empty:
                    seen_window = True
                    empty_since = None
                    shutdown_attempted = False
                elif seen_window:
                    if empty_since is None:
                        empty_since = time.monotonic()
                    if not shutdown_attempted and (stop.is_set() or time.monotonic() - empty_since >= 2):
                        # Re-check immediately before a normal, vetoable shutdown.
                        if office_empty(desktop):
                            shutdown_attempted = True
                            emit({'Slide': 0, 'SessionStatus': 'Closing empty LibreOffice session...'})
                            if desktop.terminate():
                                return 0
                            emit({'Slide': 0, 'SessionStatus': 'LibreOffice declined shutdown. No process was forced closed.'})
                if stop.is_set():
                    return 0
                if empty and shutdown_attempted:
                    emit({'Slide': 0, 'SessionStatus': 'LibreOffice declined shutdown. No process was forced closed.'})
                elif empty and seen_window:
                    emit({'Slide': 0, 'SessionStatus': 'Waiting for LibreOffice windows to finish closing...'})
                else:
                    emit(poll_state(desktop))
            except Exception as exc:
                if type(exc).__name__ in ('DisposedException', 'NoConnectException', 'ConnectionSetupException'):
                    return 0
                if stop.is_set():
                    return 0
                empty_since = None
                emit({'Slide': -1, 'Error': type(exc).__name__})
            stop.wait(.2)
    finally:
        # Only dispose bridges in this dedicated helper process, never the
        # remote desktop or its documents. This releases our UNO connection.
        desktop = remote = None
        try:
            for bridge in factory.getExistingBridges():
                try:
                    bridge.dispose()
                except Exception:
                    pass
        except Exception:
            pass


if __name__ == '__main__':
    sys.exit(main())
