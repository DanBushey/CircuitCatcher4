import pyqtgraph as pg
import pandas as pd
import ccModules2 as cc2

def saveROI(timeSeriesView):
    timeSeriesView.aroi.to_hdf(timeSeriesView.fileROI, 'roi')

def createROI(timeSeriesView, newroi, type):
    if timeSeriesView.ccroi:
        if isinstance(timeSeriesView.ccroi, list):
            for cccroi in timeSeriesView.ccroi:
                timeSeriesView.view.removeItem(cccroi)
        else:
            timeSeriesView.view.removeItem(timeSeriesView.ccroi)

    print('currentRowSelectedinTable', timeSeriesView.currentRowSelectedinTable)
    if timeSeriesView.currentRowSelectedinTable == None:
        testname = 0
        while testname in timeSeriesView.aroi.index:
            testname += 1

        if len(timeSeriesView.aroi) == 0:
            roiname = list(timeSeriesView.pullDownMenu.keys())[0]
        elif len(timeSeriesView.aroi) > 0 and not len(timeSeriesView.aroi) >= len(timeSeriesView.pullDownMenu):
            index = [i for i, name in enumerate(timeSeriesView.pullDownMenu.keys()) if name == timeSeriesView.aroi['Name'].iloc[-1]]
            if len(index) > 0:
                if index[0]+1 <= len(timeSeriesView.pullDownMenu.keys())-1:
                    roiname = list(timeSeriesView.pullDownMenu.keys())[index[0]+1]
                else:
                    roiname = list(timeSeriesView.pullDownMenu.keys())[index[0]]
            else:
                roiname = list(timeSeriesView.pullDownMenu.keys())[-1]
        elif len(timeSeriesView.aroi) >= len(timeSeriesView.pullDownMenu):
            roiname = list(timeSeriesView.pullDownMenu.keys())[-1]

        add_dict = {'Name': roiname,
                    'Color': timeSeriesView.pullDownMenu[roiname],
                    'Z:XY': {timeSeriesView.currentLayer: timeSeriesView.croi},
                    'Type': type,
                    'mask_index': cc2.convertZXYtoMask({timeSeriesView.currentLayer: timeSeriesView.croi}, timeSeriesView.image.shape),
                    'image_file': timeSeriesView.img_file,
                    'image_shape': timeSeriesView.image.shape,
                    }
        timeSeriesView.aroi.loc[testname] = pd.Series(add_dict)
    else:
        testname = timeSeriesView.aroi.index[timeSeriesView.currentRowSelectedinTable]
        currentroi = timeSeriesView.aroi['Z:XY'].loc[testname]
        currentroi[timeSeriesView.currentLayer] = timeSeriesView.croi
        timeSeriesView.aroi['mask_index'].loc[testname] = cc2.convertZXYtoMask(currentroi, timeSeriesView.image.shape)

    newroi.key = testname
    newroi.sigRegionChanged.connect(lambda roi: updateRegion(timeSeriesView, roi))
    if testname in timeSeriesView.aaroi.keys():
        timeSeriesView.view.removeItem(timeSeriesView.aaroi[testname])
    timeSeriesView.aaroi[testname] = newroi
    timeSeriesView.aaroi[testname].setPen(color=[i*255 for i in timeSeriesView.aroi['Color'].loc[testname]], width=3)
    timeSeriesView.view.addItem(timeSeriesView.aaroi[testname])
    timeSeriesView.croi = []
    timeSeriesView.ccroi = []
    timeSeriesView.change111.emit('RoiChanged')

def updateRegion(timeSeriesView, roi):
    coord = roi.getLocalHandlePositions()
    t = [[XY.x(), XY.y()] for N, XY in coord]
    timeSeriesView.aroi['Z:XY'].loc[roi.key][timeSeriesView.currentLayer] = t
    timeSeriesView.aroi['mask_index'].loc[roi.key] = cc2.convertZXYtoMask(timeSeriesView.aroi['Z:XY'].loc[roi.key], timeSeriesView.image.shape)

def circlePosition(timeSeriesView, xy):
    x = xy[0] - timeSeriesView.markerRadius/2
    y = xy[1] - timeSeriesView.markerRadius/2
    return [x, y]
