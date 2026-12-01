import uno
import unohelper
from com.sun.star.task import XJobExecutor
from urllib.parse import urlsplit

IMPLEMENTATION = "org.directpollimpress.local.InsertPoll"

class InsertPoll(unohelper.Base, XJobExecutor):
    def __init__(self, ctx):
        self.ctx = ctx
        self.sm = ctx.ServiceManager

    def service(self, name):
        return self.sm.createInstanceWithContext(name, self.ctx)

    def message(self, parent, text):
        box = self.service("com.sun.star.awt.Toolkit").createMessageBox(
            parent, uno.Enum("com.sun.star.awt.MessageBoxType", "INFOBOX"), 1,
            "DirectPoll", text)
        try:
            box.execute()
        finally:
            box.dispose()

    def ask_url(self, parent):
        model = self.service("com.sun.star.awt.UnoControlDialogModel")
        model.Width = 260
        model.Height = 88
        model.Title = "Insert DirectPoll"
        def add(name, kind, x, y, w, h, **props):
            c = model.createInstance("com.sun.star.awt." + kind)
            c.Name = name
            c.PositionX, c.PositionY, c.Width, c.Height = x, y, w, h
            for key, value in props.items():
                c.setPropertyValue(key, value)
            model.insertByName(name, c)
        add("Prompt", "UnoControlFixedTextModel", 8, 8, 244, 10,
            Label="Paste the DirectPoll result URL (not the vote or cockpit link):")
        add("URL", "UnoControlEditModel", 8, 22, 244, 14,
            Text="", TabIndex=0)
        add("Hint", "UnoControlFixedTextModel", 8, 41, 244, 12,
            Label="The poll area can be moved and resized on the slide.")
        add("Insert", "UnoControlButtonModel", 148, 64, 50, 16,
            Label="Insert", PushButtonType=1, DefaultButton=True, TabIndex=1)
        add("Cancel", "UnoControlButtonModel", 202, 64, 50, 16,
            Label="Cancel", PushButtonType=2, TabIndex=2)
        dialog = self.service("com.sun.star.awt.UnoControlDialog")
        dialog.setModel(model)
        try:
            dialog.createPeer(self.service("com.sun.star.awt.Toolkit"), parent)
            edit = dialog.getControl("URL")
            edit.setFocus()
            if dialog.execute() != 1:
                return None
            return edit.getText().strip()
        finally:
            dialog.dispose()

    def trigger(self, args):
        parent = None
        try:
            desktop = self.service("com.sun.star.frame.Desktop")
            doc = desktop.getCurrentComponent()
            if doc is None or not doc.supportsService("com.sun.star.presentation.PresentationDocument"):
                return
            controller = doc.getCurrentController()
            parent = controller.getFrame().getContainerWindow()
            if doc.isReadonly():
                self.message(parent, "This presentation is read-only.")
                return
            page = controller.getCurrentPage()
            if page is None:
                self.message(parent, "Select a slide first.")
                return
            if controller.getPropertySetInfo().hasPropertyByName("IsMasterPageMode") and controller.getPropertyValue("IsMasterPageMode"):
                self.message(parent, "Please leave master slide mode first.")
                return
            for i in range(page.getCount()):
                shape = page.getByIndex(i)
                if shape.getPropertySetInfo().hasPropertyByName("Name") and shape.Name.startswith("DirectPoll:"):
                    self.message(parent, "This slide already contains a DirectPoll placeholder. The current launcher supports one poll per slide.")
                    return
            url = self.ask_url(parent)
            if url is None:
                return
            try:
                parsed = urlsplit(url)
                valid = (parsed.scheme == "https" and parsed.netloc.lower() == "directpoll.com"
                         and parsed.path == "/r" and bool(parsed.query)
                         and not any(c.isspace() for c in url))
            except ValueError:
                valid = False
            if not valid:
                self.message(parent, "Please use a result URL beginning with https://directpoll.com/r?")
                return
            w, h = int(page.Width), int(page.Height)
            shape = doc.createInstance("com.sun.star.drawing.RectangleShape")
            page.add(shape)
            try:
                shape.setPosition(uno.createUnoStruct("com.sun.star.awt.Point", w//10, h//5))
                shape.setSize(uno.createUnoStruct("com.sun.star.awt.Size", w*8//10, h*7//10))
                shape.Name = "DirectPoll:" + url
                shape.FillStyle = uno.Enum("com.sun.star.drawing.FillStyle", "SOLID")
                shape.FillColor = 0xDCEAF7
                shape.LineColor = 0x4278AA
                shape.String = "DirectPoll - live results during slideshow"
                shape.TextHorizontalAdjust = uno.Enum("com.sun.star.drawing.TextHorizontalAdjust", "CENTER")
                shape.TextVerticalAdjust = uno.Enum("com.sun.star.drawing.TextVerticalAdjust", "CENTER")
                shape.CharColor = 0x234B70
            except Exception:
                page.remove(shape)
                raise
            try:
                controller.select(shape)
            except Exception:
                pass
        except Exception as exc:
            if parent is not None:
                self.message(parent, "Could not insert DirectPoll:\n" + str(exc))
            else:
                raise

g_ImplementationHelper = unohelper.ImplementationHelper()
g_ImplementationHelper.addImplementation(InsertPoll, IMPLEMENTATION, ("com.sun.star.task.Job", IMPLEMENTATION))
