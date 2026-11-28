def GET_CWD(state=True):
    import os as kind_os;
    FOLDER_UP = kind_os.path.dirname(kind_os.path.abspath(__file__));
    return kind_os.path.dirname(FOLDER_UP);

path_cwd = GET_CWD();
