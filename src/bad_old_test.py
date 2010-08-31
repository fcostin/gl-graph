import pygtk
pygtk.require('2.0')
import gtk.gtkgl
import gtk.gdkgl
import gobject
import OpenGL.GL
import OpenGL.GLU

import numpy
import time




last_time = 0.0

# no depth
# gtk.gdkgl.MODE_DEPTH
try:
    gl_config = gtk.gdkgl.Config(mode = (gtk.gdkgl.MODE_RGB | gtk.gdkgl.MODE_DOUBLE))
except gtk.gdkgl.NoMatches:
    gl_config = gtk.gdkgl.Config(mode = (gtk.gdkgl.MODE_RGB))

gl_area = gtk.gtkgl.DrawingArea(gl_config)
viewport_size = (800, 600)
gl_area.set_size_request(*viewport_size)

def on_realise(gl_area):
    # Get OpenGL context
    gl_context = gtk.gtkgl.widget_get_gl_context(gl_area)
    # Get actual OpenGL surface
    gl_drawable = gtk.gtkgl.widget_get_gl_drawable(gl_area)
    if not gl_drawable.gl_begin(gl_context):
        return
    # Actual OpenGL initialization code goes here
    gl_drawable.gl_end()
    return True

def on_configure(gl_area, event):
    # Get OpenGL context
    gl_context = gtk.gtkgl.widget_get_gl_context(gl_area)
    # Get actual OpenGL surface
    gl_drawable = gtk.gtkgl.widget_get_gl_drawable(gl_area)

    if not gl_drawable.gl_begin(gl_context):
        return
    # Get viewport size
    _, _, width, height = gl_area.get_allocation()
    
    OpenGL.GL.glMatrixMode(OpenGL.GL.GL_PROJECTION)
    OpenGL.GL.glLoadIdentity()
    OpenGL.GLU.gluOrtho2D(0, width, 0, height)
    OpenGL.GL.glMatrixMode(OpenGL.GL.GL_MODELVIEW)
    OpenGL.GL.glLoadIdentity()
    OpenGL.GL.glEnable(OpenGL.GL.GL_TEXTURE_2D)
    OpenGL.GL.glEnable(OpenGL.GL.GL_BLEND)
    OpenGL.GL.glBlendFunc(OpenGL.GL.GL_SRC_ALPHA, OpenGL.GL.GL_ONE_MINUS_SRC_ALPHA)
    gl_drawable.gl_end()

    return True

def on_expose(gl_area, event):
    # Get OpenGL context
    gl_context = gtk.gtkgl.widget_get_gl_context(gl_area)
    # Get actual OpenGL surface
    gl_drawable = gtk.gtkgl.widget_get_gl_drawable(gl_area)

    if not gl_drawable.gl_begin(gl_context):
        return
    
    OpenGL.GL.glClear(OpenGL.GL.GL_COLOR_BUFFER_BIT)
    
    t = time.time()
    global last_time
    print 'fps : %s' % str(1.0 / (t - last_time))
    last_time = t
    
    n = 10000
    vertices = numpy.empty((3 * n, 2), dtype = numpy.float32)
    vertices[::3, 0] = numpy.random.uniform(0.0, 800.0, n)
    vertices[::3, 1] = numpy.random.uniform(0.0, 600.0, n)
    vertices[1::3, 0] = vertices[::3, 0] + 50.0
    vertices[1::3, 1] = vertices[::3, 1]
    vertices[2::3, 0] = vertices[::3, 0]
    vertices[2::3, 1] = vertices[::3, 1] + 50.0
    
    texture_coords = numpy.zeros((3 * n, 2), dtype = numpy.float32)
    texture_coords[1::3, 0] = texture_coords[::3, 0] + 1.0
    texture_coords[1::3, 1] = texture_coords[::3, 1]
    texture_coords[2::3, 0] = texture_coords[::3, 0]
    texture_coords[2::3, 1] = texture_coords[::3, 1] + 1.0
    
    indices=numpy.arange(3*n, dtype = numpy.int32)

    OpenGL.GL.glEnableClientState(OpenGL.GL.GL_VERTEX_ARRAY)
    OpenGL.GL.glVertexPointerf(vertices)
    OpenGL.GL.glEnableClientState(OpenGL.GL.GL_TEXTURE_COORD_ARRAY)
    global tex
    OpenGL.GL.glBindTexture(OpenGL.GL.GL_TEXTURE_2D, tex.handle)
    OpenGL.GL.glTexCoordPointerf(texture_coords)
    OpenGL.GL.glDrawElementsui(OpenGL.GL.GL_TRIANGLES, indices)
    
    if gl_drawable.is_double_buffered():
        gl_drawable.swap_buffers()
    else:
        OpenGL.GL.glFlush()

    gl_drawable.gl_end()
    return True

def on_map(gl_area, event):
    gobject.timeout_add(1000 // 60, idle, gl_area)

def on_destroy(widget, data = None):
    gtk.main_quit()

def idle(gl_area):
    if gl_area.window is None:
        # this can happen when the window is destroyed
        return True
    # ACTUAL COMPUTATION GOES HERE
    # ... code goes here ... ie update logic, move things
    
    # Invalidate window
    gl_area.window.invalidate_rect(gl_area.allocation, False)
    # Update window synchronously
    gl_area.window.process_updates(False)
    return True
    
gl_area.connect_after('realize', on_realise)
gl_area.connect('configure_event', on_configure)
gl_area.connect('expose_event', on_expose)
gl_area.connect('map_event', on_map)

window = gtk.Window(gtk.WINDOW_TOPLEVEL)
window.connect('destroy', on_destroy)
window.set_border_width(10)
window.add(gl_area)
gl_area.show()
window.show()

import texture
tex = texture.load('test.png')
print str(tex)

gtk.main()
