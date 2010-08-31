import pygtk
pygtk.require('2.0')
import gtk.gtkgl
import gtk.gdkgl
import gobject
import OpenGL.GL as GL
import OpenGL.GLU as GLU

try:
    gl_config = gtk.gdkgl.Config(mode = (gtk.gdkgl.MODE_RGB | gtk.gdkgl.MODE_DOUBLE))
except gtk.gdkgl.NoMatches:
    gl_config = gtk.gdkgl.Config(mode = (gtk.gdkgl.MODE_RGB))

class Skeleton(object):
    def __init__(self, init, draw, update, target_fps, target_size):
        assert hasattr(draw, '__call__')
        assert hasattr(update, '__call__')
        assert 0 < target_fps
        self.init = init
        self.draw = draw
        self.update = update
        self.target_fps = target_fps
        self.target_size = target_size
        
        self.width = None
        self.height = None
        self.gl_area = gtk.gtkgl.DrawingArea(gl_config)
        self.gl_area.set_size_request(target_size[0], target_size[1])
        
        self.gl_area.connect_after('realize', self.on_realise)
        self.gl_area.connect('configure_event', self.on_configure)
        self.gl_area.connect('expose_event', self.on_expose)
        self.gl_area.connect('map_event', self.on_map)
    
    def on_realise(self, gl_area):
        gl_context = gtk.gtkgl.widget_get_gl_context(gl_area)
        gl_drawable = gtk.gtkgl.widget_get_gl_drawable(gl_area)
        if not gl_drawable.gl_begin(gl_context):
            return
        # opengl init here ?
        self.init(gl_context)
        gl_drawable.gl_end()
        return True
    
    def on_configure(self, gl_area, event):
        gl_context = gtk.gtkgl.widget_get_gl_context(gl_area)
        gl_drawable = gtk.gtkgl.widget_get_gl_drawable(gl_area)
        if not gl_drawable.gl_begin(gl_context):
            return
        # get viewport size
        _, _, width, height = gl_area.get_allocation()
        GL.glMatrixMode(GL.GL_PROJECTION)
        GL.glLoadIdentity()
        GLU.gluOrtho2D(0, width, 0, height)
        GL.glMatrixMode(GL.GL_MODELVIEW)
        GL.glLoadIdentity()
        gl_drawable.gl_end()
        return True
    
    def on_expose(self, gl_area, event):
        gl_context = gtk.gtkgl.widget_get_gl_context(gl_area)
        gl_drawable = gtk.gtkgl.widget_get_gl_drawable(gl_area)
        if not gl_drawable.gl_begin(gl_context):
            return
        # pass the gl context to the draw callback
        self.draw(gl_context)
        if gl_drawable.is_double_buffered():
            gl_drawable.swap_buffers()
        else:
            GL.glFlush()
    
        gl_drawable.gl_end()
        return True
    
    def on_map(self, gl_area, event):
        gobject.timeout_add(int(1000 / self.target_fps), self.on_idle, gl_area)

    def on_idle(self, gl_area):
        if gl_area.window is None:
            # this can happen when the window is destroyed
            return True
        # hit the update callback
        self.update()
        gl_area.window.invalidate_rect(gl_area.allocation, False)
        # Update window synchronously
        gl_area.window.process_updates(False)
        return True

