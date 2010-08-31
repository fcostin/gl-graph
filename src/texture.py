"""
simple opengl texture wrapper. uses PIL to load image
"""

import Image
import OpenGL.GL as GL
import numpy

def load(image_file_name):
    image = Image.open(image_file_name)
    tex = Texture(
        data = numpy.array(list(image.getdata()), numpy.int8),
        shape = (image.size[0], image.size[1])
    )
    return tex

class Texture(object):
    def __init__(self, data, shape):
        self.data = data
        self.shape = shape
        self.handle = None
        
    def create(self):
        assert GL.glIsEnabled(GL.GL_TEXTURE_2D)
        self.handle = GL.glGenTextures(1)
        GL.glPixelStorei(GL.GL_UNPACK_ALIGNMENT,1)
        self.bind()
        GL.glTexParameterf(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_WRAP_S, GL.GL_CLAMP)
        GL.glTexParameterf(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_WRAP_T, GL.GL_CLAMP)
        GL.glTexParameterf(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_MAG_FILTER, GL.GL_LINEAR)
        GL.glTexParameterf(GL.GL_TEXTURE_2D, GL.GL_TEXTURE_MIN_FILTER, GL.GL_LINEAR)
        GL.glTexImage2D(
            GL.GL_TEXTURE_2D,
            0,
            GL.GL_RGBA,
            self.shape[0],
            self.shape[1],
            0,
            GL.GL_RGBA,
            GL.GL_UNSIGNED_BYTE,
            self.data
        )
    
    def bind(self):
        if self.handle is None:
            raise RuntimeError('texture must be created first')
        GL.glBindTexture(GL.GL_TEXTURE_2D, self.handle)
    
    def __str__(self):
        return 'Texture<shape=%s, handle=%s>' % (self.shape, self.handle)
    
    def __del__(self):
        # xxx todo is this sufficient?
        GL.glDeleteTextures(self.handle)
        