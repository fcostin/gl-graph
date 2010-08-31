import gtk
import gl_skeleton
import texture

import OpenGL.GL as GL
import numpy


def main():
    
    tex = texture.load('test.png')
    
    
    def init(gl_context):
        GL.glEnable(GL.GL_TEXTURE_2D)
        GL.glEnable(GL.GL_BLEND)
        GL.glBlendFunc(GL.GL_SRC_ALPHA, GL.GL_ONE_MINUS_SRC_ALPHA)
        tex.create()
    
    def draw(gl_context):
        GL.glClear(GL.GL_COLOR_BUFFER_BIT)
        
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
    
        GL.glEnableClientState(GL.GL_VERTEX_ARRAY)
        GL.glVertexPointerf(vertices)
        
        GL.glEnableClientState(GL.GL_TEXTURE_COORD_ARRAY)
        tex.bind()
        GL.glTexCoordPointerf(texture_coords)
        
        GL.glDrawElementsui(GL.GL_TRIANGLES, indices)
    
    
    def update():
        pass
    
    skeleton = gl_skeleton.Skeleton(
        init,
        draw,
        update,
        target_fps = 60.0,
        target_size = (800, 600)
    )
    
    def on_destroy(widget, data = None):
        gtk.main_quit()
    
    window = gtk.Window(gtk.WINDOW_TOPLEVEL)
    window.connect('destroy', on_destroy)
    window.set_border_width(10)
    window.add(skeleton.gl_area)
    skeleton.gl_area.show()
    window.show()
    gtk.main()

if __name__ == '__main__':
    main()