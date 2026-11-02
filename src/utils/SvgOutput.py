class SvgOutput:
    def __init__(self):
        self.min_x = 0
        self.min_y = 0
        self.max_x = 0
        self.max_y = 0

        self.lines = []

    def draw_line(self, x1: float, y1: float, x2: float, y2: float, color: int):
        self.lines.append((x1, y1, x2, y2, color))

        # bounding box calculations
        self.min_x = min(self.min_x, x1, x2)
        self.max_x = max(self.max_x, x1, x2)
        self.min_y = min(self.min_y, y1, y2)
        self.max_y = max(self.max_y, y1, y2)

    def svg(self, padding = 10) -> str:
        svg_element = '<svg viewBox="{} {} {} {}" xmlns="http://www.w3.org/2000/svg">'.format(self.min_x-padding, self.min_y-padding, self.max_x - self.min_x + (padding * 2), self.max_y - self.min_y + (padding * 2))
        svg_element += '<rect x="{}" y ="{}" width="100%" height="100%" fill="white" />'.format(self.min_x-padding, self.min_y-padding) #FOR BACKGROUND COLOR
        for line in self.lines:
            svg_element += '<line x1="{}" y1="{}" x2="{}" y2="{}" stroke="#{:06x}" />'.format(*line)
        svg_element += '</svg>'
        return svg_element
