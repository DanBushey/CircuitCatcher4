import pandas as pd
from itertools import cycle
import re
import numpy as np
import matplotlib.pyplot as plt





def read_spread(file, sheet=0, index_col=None, header=None):
    if 'ods' in file:
        engine = 'odf'
        frame = pd.read_excel(file, sheet_name=sheet, engine=engine,index_col=index_col, header=header)
    elif 'cvs' in file:
        frame= pd.read_csv( str(target_folder / parameters_file), index_col=index_col, header=header)
    else:
        engine = 'openpyxl'
        frame = pd.read_excel(file, sheet_name=sheet, engine=engine,index_col=index_col, header=header)
    return frame

def write_spread(frame, file, index=False):
    if 'ods' in file:
        engine = 'odf'
    else:
        engine = 'openpyxl'
    
    return frame.to_excel(file, engine=engine, index=index)


def generate_colors():
    """
    Generates a cycle of distinct, colorblind-friendly colors.
    """
    # Colorblind-friendly palette from Paul Tol's palettes
    colorblind_friendly_palette = [
        (0.0, 0.447, 0.698),  # Blue
        (0.871, 0.325, 0.098),  # Vermillion
        (0.9, 0.6, 0.0),  # Orange
        (0.337, 0.706, 0.914),  # Sky Blue
        (0.0, 0.62, 0.451),  # Green
        (0.941, 0.894, 0.259),  # Yellow
        (0.8, 0.475, 0.655),  # Pink
        (0.6, 0.6, 0.6),  # Gray
    ]
    return cycle(colorblind_friendly_palette)


def clean_filename(filename):
    # Remove all invalid characters for filenames (and periods)
    return re.sub(r'[<>:"/\\|?*\.\s]', '', filename)
    
    
    
class AxesLayout:
    '''
    row_names == list of classes to include in rows
    col_names == list of classes to include columns
    header == {'row" : nameOfRow, 'column' : nameOfColumn}
    '''
    def __init__(self, row_names, col_names, headers, xmargin=0.1, ymargin=0.1, xbuffer = 0.02, ybuffer=0.02):
        row_names.reverse()
        self.row_names = row_names[::-1]
        self.col_names = col_names
        self.headers =  headers
        self.xmargin = xmargin
        self.ymargin = ymargin
        self.xbuffer = xbuffer
        self.ybuffer = ybuffer
        self.df = self._compute_layout()
    
    def _compute_col_params(self):
        n_rows = len(self.row_names)
        total_height = 1 - 2 * self.ymargin
        ywidth = (total_height - (n_rows - 1) * self.ybuffer) / n_rows
        row_params = {}
        for i, row in enumerate(self.row_names):
            y_start = 1 - self.ymargin - (i + 1) * ywidth - i * self.ybuffer
            row_params[row] = (y_start, ywidth)
        return row_params
    
    def _compute_row_params(self):
        n_cols = len(self.col_names)
        total_width = 1 - 2 * self.xmargin
        xwidth = (total_width - (n_cols - 1) * self.xbuffer) / n_cols
        col_params = {}
        for j, col in enumerate(self.col_names):
            x_start = self.xmargin + j * (xwidth + self.xbuffer)
            col_params[col] = (x_start, xwidth)
        
        return col_params
    
    def _compute_layout(self):
        row_params = self._compute_row_params()
        col_params = self._compute_col_params()
        
        data = []
        for col, (y_start, ywidth) in row_params.items():
            for row, (x_start, xwidth) in col_params.items():
                data.append([row, col, y_start, x_start, ywidth, xwidth])
        
        return pd.DataFrame(data, columns=[self.headers['row'], self.headers['column'], "X Start", "Y Start", "X Width", "Y Width"])
    
    def get_dataframe(self):
        return self.df
        
        
        
class divide_canvas_space:
	'''
	nrows = number of rows (1 is minimum)
	ncols = number of columns (1 is minimum)
	Xstart = x start position on canvas
	Ystart = y start position on canvas
	Xwidth = Xwidth in canvas
	YWidth = YWidth in canvas
	Xbuffer = distance between axis along x. Spacing is in canvas coordiates
	Ybuffer = distance between axis along y. Spacing is in canvas coordinates
	Xratio = ratio of x axis width. Length == nrows, sum(Xratio) = 1.  First axis is at bottom of canvas
	Yraito = same as Xratio but relative height for each x axis. First axis is left on canvas
	'''
	def __init__(self, nrow, ncol, Xstart, Ystart, Xwidth, Ywidth, Xbuffer, Ybuffer, Xratio, Yratio):
		self.nrow = nrow
		self.ncol = ncol
		self.Xstart = Xstart
		self.Ystart = Ystart
		self.Xwidth = Xwidth
		self.Ywidth = Ywidth
		self.Xbuffer = Xbuffer
		self.Ybuffer = Ybuffer
		self.Xratio = Xratio
		self.Yratio = Yratio
		self.df = self._compute_layout()
    
	def _compute_row_params(self):
		ytotalwidth = self.Ywidth - (self.nrow-1)*self.Ybuffer
		#get width for each axis
		ratios = np.array(self.Yratio)
		lengths = ytotalwidth * ratios
		#calculating starts
		cols = {}
		for i, cratio in enumerate(self.Yratio):
			ccol = {}
			ccol['Ystart'] = i*(self.Ybuffer) + lengths[:i].sum() + self.Ystart
			ccol['Ywidth'] = lengths[i]
			cols[i] = (ccol['Ystart'], ccol['Ywidth'])
		return cols
    
	def _compute_col_params(self):
		xtotalwidth = self.Xwidth - (self.nrow-1)*self.Xbuffer
		#get width for each axis
		ratios = np.array(self.Xratio)
		lengths = xtotalwidth * ratios
		#calculating starts
		rows = {}
		for i, cratio in enumerate(self.Xratio):
			ccol = {}
			ccol['Xstart'] = i*(self.Xbuffer) + lengths[:i].sum() + self.Xstart #Xstart
			ccol['Xwidth'] = lengths[i] #xwidth
			rows[i] = (ccol['Xstart'], ccol['Xwidth'])
		return rows
    
	def _compute_layout(self):
		row_params = self._compute_row_params()
		col_params = self._compute_col_params()
		
		data = []
		for row, (y_start, ywidth) in row_params.items():
			for col, (x_start, xwidth) in col_params.items():
				data.append([row, col, x_start, y_start, xwidth, ywidth])
		
		return pd.DataFrame(data, columns=["Row", "Column", "X Start", "Y Start", "X Width", "Y Width"])

	def get_dataframe(self):
		return self.df
        
def convertTableToFrame(str1):
    #used to convert the Matlab table to a pandas dataframe
    str2 = str1.replace('nan', 'np.nan')
    str2 = str2.replace('array', 'np.array')
    t  = eval(str2)
    t = pd.DataFrame(t)
    return t
    
    
def get_cmap(n, name='Set1'):
    '''Returns a function that maps each index in 0, 1, ..., n-1 to a distinct 
    RGB color; the keyword argument name must be a standard mpl colormap name.'''
    values = np.linspace(0, 1, n)
    cmap = plt.get_cmap(name)
    colors = [cmap(value) for value in values]
    return colors
''' test
ccolors = get_cmap(15, 'cool')
for i, cc in enumerate(ccolors):
    plt.plot([0,10],[i,i], color=cc)
'''

import numpy as np

def select_rows_by_index_levels(data, index_selector):
    """
    Create a boolean mask for selecting rows based on MultiIndex level values.
    Works for both DataFrames and MultiIndexes.

    Parameters
    ----------
    data : pd.DataFrame or pd.MultiIndex
        Input data (MultiIndex or DataFrame).
    index_selector : dict
        Keys are index level names, values are desired matches (single or list).

    Returns
    -------
    pd.Series : Boolean mask.
    """
    # Get index if MultiIndex, else leave as DataFrame
    if isinstance(data, pd.MultiIndex):
        df = data.to_frame(index=False)
    elif isinstance(data, pd.DataFrame):
        df = data.reset_index()
    else:
        raise ValueError("Input must be a pandas DataFrame or MultiIndex.")

    # Start with all True
    mask = pd.Series(True, index=df.index)

    for level_name, value in index_selector.items():
        if level_name not in df.columns:
            raise KeyError(f"Level '{level_name}' not found in index or columns.")
        
        col = df[level_name]

        # Handle scalar or iterable values + NaN
        if isinstance(value, (list, tuple, set)):
            nan_in_values = any(pd.isna(v) for v in value)
            mask_part = col.isin(value)
            if nan_in_values:
                mask_part |= pd.isna(col)
        else:
            mask_part = pd.isna(col) if pd.isna(value) else (col == value)

        mask &= mask_part

    # Reindex mask to match original
    if isinstance(data, pd.DataFrame):
        mask.index = data.index
    else:
        mask.index = data

    return mask

