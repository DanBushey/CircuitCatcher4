import os
import numpy as np
import pandas as pd
import tables
from pyqtgraph.Qt import QtWidgets, QtGui
import tifffile
import ccModules2 as cc2
import loadImageDialogue
import ccModROI

def importimage(imagefile):
    return np.squeeze(tifffile.imread(str(imagefile)))

def getFileList(targetdir):
    #get the list of files in the targetdir
    list1 = os.listdir(targetdir)
    filelist=[]
    dirlist=[]
    for int1 in list1:
        fulldir = targetdir + "/" + int1
        if os.path.isfile(fulldir):
            dirlist.append(fulldir)
            filelist.append(int1)

    full_list=pd.DataFrame({'file': filelist, 'path': dirlist})
    return full_list

def getFileContString(targetdir, string1):
    filelist=getFileList(targetdir)
    if len(filelist) > 0:
        indx=filelist['file'].str.contains(string1)
        filenames=filelist['file'][indx]
        indx2=np.where(indx)
    else:
        filenames = filelist['file']
        indx2 = ([],)
    return filenames, indx2

def normalizeImageIntensity(image):
    image = image-np.min(image)
    return image / np.max(image) * np.iinfo(image.dtype).max

def loadTimeSeries(folder1):
    files, index = getFileContString(folder1, '.tif')
    img1 = importimage(os.path.join(folder1, files[0]))
    imgStack = np.zeros([len(files), img1.shape[0], img1.shape[1], img1.shape[2]], dtype = np.uint8)
    imgStack[0, :, :, :] = normalizeImageIntensity(img1)
    for i, cfile in enumerate(files[1:].values):
        imgStack[i+1, :, :, :] = normalizeImageIntensity(importimage(os.path.join(folder1, cfile)))
    return imgStack

def channelsToAdd(value):
    channelsToAdd =[]
    if value.r ==2:
        channelsToAdd.append(0)
    if value.g ==2:
        channelsToAdd.append(1)
    if value.b ==2:
        channelsToAdd.append(2)
    return channelsToAdd

def loadImageDialogueFunct(timeSeriesView):
    fileName = QtWidgets.QFileDialog.getOpenFileName(timeSeriesView, 'Open Image File', directory = timeSeriesView.placeHolderPath)
    if isinstance(fileName, tuple):
        timeSeriesView.img_file = fileName[0]
        loadImage(timeSeriesView, fileName[0])
    else:
        timeSeriesView.img_file = str(fileName)
        loadImage(timeSeriesView, str(fileName))

def loadImage(timeSeriesView, pathfile):
    if hasattr(timeSeriesView, 'fileROI'):
        ccModROI.saveROI(timeSeriesView)

    if timeSeriesView.image_file_list == None:
        timeSeriesView.placeHolderPath, filename = os.path.split(str(pathfile))
    else:
        index = [i for i, file1 in enumerate(timeSeriesView.image_file_list) if file1 == pathfile]
        if index[0] + 1 <= len(timeSeriesView.image_file_list):
            timeSeriesView.placeHolderPath = timeSeriesView.image_file_list[index[0]+1]
        else:
            timeSeriesView.placeHolderPath, filename = os.path.split(str(pathfile))

        frame = pd.read_excel(timeSeriesView.output_file, index_col=0)
        index = [i for i, file1 in enumerate(frame['Image_File'].values) if file1 == pathfile]
        frame = frame.drop(frame.index[index[0]])
        frame.to_excel(timeSeriesView.output_file)

    path1, filename1 = os.path.split(str(pathfile))
    lb = loadImageDialogue.ImageChoice(workingdirectory = path1, filename=filename1)
    returnCode=lb.exec_()
    value = lb.GetValue()
    timeSeriesView.currentRowSelectedinTable = None

    channels = channelsToAdd(value) #which channels will include image data
    if not '.hdf5' in pathfile:
        #load first image
        image = cc2.load_tif(pathfile)
        if value.loadtimeseries !=2:
            imgRGB = np.zeros([1, image.shape[0], image.shape[1], image.shape[2], 3], dtype=image.dtype)
            for cc in channels:
                imgRGB[0,:,:,:, cc] = image
        else:
            files, index = getFileContString(timeSeriesView.placeHolderPath, '.tif')
            imgRGB = np.zeros([len(files), image.shape[0], image.shape[1], image.shape[2], 3], dtype=image.dtype)
            for cc in channels:
                imgRGB[0, :, :, :, cc] = image
            for i, cfile in enumerate(files[1:].values):
                image = importimage(os.path.join(timeSeriesView.placeHolderPath, cfile))
                for cc in channels:
                    imgRGB[i+1, :, :, :, cc] = image
        imgRGB = np.rollaxis(imgRGB, 3, 2)
    elif 'hdf5' in pathfile:
        imgRGB_file = tables.open_file(pathfile, mode='r')
        if imgRGB_file.__contains__('/minmax'):
            timeSeriesView.minmax = imgRGB_file.root.minmax[:]
        imgRGB = imgRGB_file.root.data
        size1 = imgRGB.shape[0]
        for dim in imgRGB.shape[1:]:
            size1 = size1 * dim
        if size1 < 350*512*512:
            imgRGB = imgRGB[:]
        else:
            imgRGB.size =size1

    if value.pathToSecondaryImage != None:
        imgRGB = normalizeImageIntensity(imgRGB)
        image = importimage( value.pathToSecondaryImage)
        image = np.rollaxis(image, 2, 1)
        image = normalizeImageIntensity(image)
        channels2 = np.setdiff1d([0,1,2], channels)
        for ch in channels2:
            for time in range(imgRGB.shape[0]):
                imgRGB[time, :, :, :, ch] = image

    timeSeriesView.fileROI = value.pathToMaskFile
    if os.path.isfile(timeSeriesView.fileROI):
        timeSeriesView.aroi = pd.read_hdf(timeSeriesView.fileROI, 'roi')
    else:
        timeSeriesView.aroi = pd.DataFrame(columns=timeSeriesView.aroicolumns)

    timeSeriesView.setImage(imgRGB,  axes = {'t': 0, 'z':1, 'x':3, 'y':2, 'c':4}, fileROI= timeSeriesView.fileROI)
    timeSeriesView.change111.emit('RoiChanged')
