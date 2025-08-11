#
# LOFT :- Look Organise Filter Tidy
#
# Powered by Sai Sridhar V and Chaithanya kalidindi
# Date : 03 / Apr / 2023
# First Production Cut (v1.0) : 06 / Apr / 2023

# =========================================================================================================================================================================================

# Issues / Fixes / Enhancements History
# ------------------------------------
# SAI : 25/07/23 - Utilised st.error, st.info, st.toast and st.success methods for respective messages.
#             - Added .unique for set difference on columns between Files.
#
# SAEED : 1/09/23 Added new checks for Sales, Stocks, Promotions, Prices Files.
#added comment - 25 Jan 2024
#
#
#
#
# =========================================================================================================================================================================================
# Import Packages
# ---------------
import streamlit as st
from PIL import Image
import pandas as pd
import numpy as np
import plotly.express as px
import datetime as dt
from io import BytesIO

# ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# Image Uploads 
# -------------
st.set_page_config(page_title="LOFT Services",layout = "wide")
#
# ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# File Uploads 
# ------------
st.subheader('File Upload')
#st.info('All files to be Uploaded should be in **"latin-1" encoding** and **";" delimited**', icon="ℹ️")
delimiter_options = {
    ";": "Semi Colon (;)",
    ",": "Comma (,)",
    "|": "Pipe (|)",
    r"\t": "Tab"
}


delimit_col1, delimit_col2, delimit_col3, delimit_col4, delimit_col5,delimit_col6,delimit_col7,delimit_col8 = st.columns(8)
with delimit_col1:
    selected_delimiter = st.selectbox("Select a delimiter", list(delimiter_options.values()))
    selected_symbol = [symbol for symbol, word in delimiter_options.items() if word == selected_delimiter][0]
# Products File Upload
products_file = st.file_uploader("Product File")
# Locations File Upload
locations_file = st.file_uploader("Location File")
# Sales File Upload
sales_file = st.file_uploader("Sales File")
# Prices File Upload
prices_file = st.file_uploader("Prices File")
# Stocks File Upload
stocks_file = st.file_uploader("Stocks File")
# Promotions File Upload
promotions_file = st.file_uploader("Promotions File")

# ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# Session State Initializations
# -----------------------------
if 'df_prod_subselect' not in st.session_state :
    st.session_state.df_prod_subselect = ''
if 'df_loc_subselect' not in st.session_state :
    st.session_state.df_loc_subselect = ''
if 'df_sales_subselect' not in st.session_state :
    st.session_state.df_sales_subselect = ''
if 'df_prices_subselect' not in st.session_state :
    st.session_state.df_prices_subselect = ''
if 'df_stocks_subselect' not in st.session_state :
    st.session_state.df_stocks_subselect = ''
if 'df_promotions_subselect' not in st.session_state :
    st.session_state.df_promotions_subselect = ''

# ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# Functions Declarations
# ----------------------

# Check Null Aggregate
def check_null_Agg(ip_DataFrame_for_null_check,op_DataFrame_for_null_check):
    op_DataFrame_for_null_check = ip_DataFrame_for_null_check.copy(deep = True)
    columns = list(op_DataFrame_for_null_check.columns)
    
    op_DataFrame_for_null_check_list = pd.DataFrame()
    op_DataFrame_for_null_check_list = op_DataFrame_for_null_check.isna().any()
    
    for idx in range(len(columns)):
        if op_DataFrame_for_null_check_list[(columns[idx])] == True:
            op_DataFrame_for_null_check[columns[idx]+'_null'] = np.where(op_DataFrame_for_null_check[columns[idx]].isna(),1,0)
    
    op_DataFrame_diff = pd.DataFrame()
    op_DataFrame_diff = op_DataFrame_for_null_check[~op_DataFrame_for_null_check.isin(ip_DataFrame_for_null_check)].dropna(axis=1)

    op_DataFrame_for_null_check['Null_agg'] = op_DataFrame_diff.sum(axis = 1)
    return op_DataFrame_for_null_check

# Check Duplicates at Keyfield and Row Level
def row_find_duplicates(ip_DataFrame_for_dup_check,op_DataFrame_row_dup,KeyField):
    op_DataFrame_row_dup = ip_DataFrame_for_dup_check.copy(deep = True)
    op_DataFrame_row_dup['KeyField_is_Dup'] = np.where(op_DataFrame_row_dup.duplicated(subset=KeyField),1,0)
    op_DataFrame_row_dup['Row_is_Dup'] = np.where(op_DataFrame_row_dup.duplicated(),1,0)
    return op_DataFrame_row_dup

# Check Parent - Child relation Ship (Hierarchy)
def hierarchy_check(ip_DataFrame_for_Hierarchy_check,op_DataFrame_for_Hierarchy_check,hierarchy_list):
    temp_df = pd.DataFrame()
    op_DataFrame_for_Hierarchy_check = ip_DataFrame_for_Hierarchy_check.copy(deep = True)
    for i in range(len(hierarchy_list)-1):
        parent = hierarchy_list[i]
        child = hierarchy_list[i+1]

        if child in(op_DataFrame_for_Hierarchy_check.columns):
            temp_df= op_DataFrame_for_Hierarchy_check.groupby([child])[parent].nunique().reset_index(name='Hier_Chk_from_'+str(child)+'_to_'+str(parent))
            temp_df = temp_df[temp_df['Hier_Chk_from_' + str(child) + '_to_'+str(parent)]>1]
            temp_df = temp_df.dropna(axis = 1, how = 'all')
            if not temp_df.empty:
                op_DataFrame_for_Hierarchy_check = pd.merge(op_DataFrame_for_Hierarchy_check,temp_df,on = child,how = "left" )
    return op_DataFrame_for_Hierarchy_check

# Check Parent - Child relation Ship (Hierarchy) as a summary file
def hierarchy_check_summary(ip_DataFrame_for_Hierarchy_check,op_DataFrame_for_Hierarchy_check_summary,hierarchy_list):
    temp_df_blank = pd.DataFrame()
    op_DataFrame_for_Hierarchy_check_summary = ip_DataFrame_for_Hierarchy_check.copy(deep = True)

    for i in range(len(hierarchy_list)-1):
        parent = hierarchy_list[i]
        child = hierarchy_list[i+1]

        if child in (op_DataFrame_for_Hierarchy_check_summary.columns):
            # Hierarchy Check
            temp_df_summary = pd.DataFrame()
            temp_df_summary = op_DataFrame_for_Hierarchy_check_summary.groupby([child],as_index = False).agg(count = pd.NamedAgg(column = parent,aggfunc = "nunique"))
            temp_df_summary = temp_df_summary.dropna(axis = 1, how = 'all')
            temp_df_summary = pd.merge(op_DataFrame_for_Hierarchy_check_summary,temp_df_summary,on = child,how = "left" )
            temp_df_summary = temp_df_summary[temp_df_summary['count']>1]
            temp_df_summary = temp_df_summary[[child,parent,'count']]
            temp_df_summary['Relationship'] = str(child)+'_to_'+str(parent)
            temp_df_summary = temp_df_summary.rename(columns = {child:'Entity_From',parent:'Entity_To'})
            temp_df_summary = temp_df_summary.drop_duplicates()

            temp_df_blank = pd.concat([temp_df_blank,temp_df_summary],axis=0)

    op_DataFrame_for_Hierarchy_check_summary = temp_df_blank

    return op_DataFrame_for_Hierarchy_check_summary

# Check Mapping fields relationship
def mapping_check_exhaustive_set(ip_DataFrame_for_Mappings_check,op_DataFrame_for_Mappings_check,Mapping_list):
    temp_df = pd.DataFrame()
    op_DataFrame_for_Mappings_check = ip_DataFrame_for_Mappings_check.copy(deep = True)
    
    for i in range(len(Mapping_list)):
        parent = Mapping_list[i][0]
        child = Mapping_list[i][1]

        if (parent in(op_DataFrame_for_Mappings_check.columns)) and (child in(op_DataFrame_for_Mappings_check.columns)):
           
            temp_df = op_DataFrame_for_Mappings_check.groupby([parent])[child].nunique().reset_index(name='Map_Chk_from_' + str(parent) + '_to_' + str(child))
            temp_df = temp_df[temp_df['Map_Chk_from_' + str(parent)+ '_to_' + str(child)]>1]
            temp_df = temp_df.dropna(axis = 1, how = 'all')
            if not temp_df.empty:
                op_DataFrame_for_Mappings_check = pd.merge(op_DataFrame_for_Mappings_check,temp_df,on = parent,how = "left" )
            
            temp_df = op_DataFrame_for_Mappings_check.groupby([child])[parent].nunique().reset_index(name='Map_Chk_from_' + str(child) + '_to_' + str(parent))
            temp_df = temp_df[temp_df['Map_Chk_from_'+str(child)+'_to_'+str(parent)]>1]
            temp_df = temp_df.dropna(axis = 1, how = 'all')
            if not temp_df.empty:
                op_DataFrame_for_Mappings_check = pd.merge(op_DataFrame_for_Mappings_check,temp_df,on = child,how = "left" )
    return op_DataFrame_for_Mappings_check

# Check Mapping fields relation Ship as a summary File
def mapping_check_summary(ip_DataFrame_for_Mappings_check,op_DataFrame_for_Mappings_check_summary,Mapping_list):
    temp_df_blank = pd.DataFrame()

    op_DataFrame_for_Mappings_check_summary = ip_DataFrame_for_Mappings_check.copy(deep = True)
    
    for i in range(len(Mapping_list)):
        parent = Mapping_list[i][0]
        child = Mapping_list[i][1]

        if (parent in(op_DataFrame_for_Mappings_check_summary.columns)) and (child in(op_DataFrame_for_Mappings_check_summary.columns)):
            
            # Parent to Child 1 1 Mapping
            temp_df_summary = pd.DataFrame()
            temp_df_summary = op_DataFrame_for_Mappings_check_summary.groupby([parent],as_index = False).agg(count = pd.NamedAgg(column = child,aggfunc = "nunique"))
            temp_df_summary = pd.merge(op_DataFrame_for_Mappings_check_summary,temp_df_summary,on = parent,how = "left" )
            temp_df_summary = temp_df_summary[temp_df_summary['count']>1]
            temp_df_summary = temp_df_summary[[parent,child,'count']]
            temp_df_summary['Relationship'] = str(parent)+'_to_'+str(child)
            temp_df_summary = temp_df_summary.rename(columns = {parent:'Entity_From',child:'Entity_To'})
            temp_df_summary = temp_df_summary.drop_duplicates()

            temp_df_blank = pd.concat([temp_df_blank,temp_df_summary],axis=0)

            # Child to Parent 1 1 Mapping
            temp_df_summary = pd.DataFrame()
            temp_df_summary = op_DataFrame_for_Mappings_check_summary.groupby([child],as_index = False).agg(count = pd.NamedAgg(column = parent,aggfunc = "nunique"))
            temp_df_summary = pd.merge(op_DataFrame_for_Mappings_check_summary,temp_df_summary,on = child,how = "left" )
            temp_df_summary = temp_df_summary[temp_df_summary['count']>1]
            temp_df_summary = temp_df_summary[[child,parent,'count']]
            temp_df_summary['Relationship'] = str(child)+'_to_'+str(parent)
            temp_df_summary = temp_df_summary.rename(columns = {child:'Entity_From',parent:'Entity_To'})
            temp_df_summary = temp_df_summary.drop_duplicates()
            temp_df_blank = pd.concat([temp_df_blank,temp_df_summary],axis=0)

    op_DataFrame_for_Mappings_check_summary = temp_df_blank
    
    return op_DataFrame_for_Mappings_check_summary
    
# Check the relations between two Data Frames
def set_diff(df1_set_check_name,df1_set_check,df2_set_check_name,df2_set_check,Column_name,Df_Differences): 
    
    set_diff_1 = pd.DataFrame()
    set_diff_2 = pd.DataFrame()
    set_diff_3 = pd.DataFrame()
    
    st.toast('Working on the set Differences on the Data Frame : 1/3 ')
    col_name = 'In'+'_'+ df1_set_check_name +'_'+'Not_in'+ '_'+df2_set_check_name+'_'+Column_name
    value = list(set(df1_set_check[Column_name].unique()) - set(df2_set_check[Column_name].unique()))
    set_diff_1[col_name] = value
    
    st.toast('Working on the set Differences on the Data Frame : 2/3 ')
    col_name = 'In'+'_'+ df2_set_check_name +'_'+'Not_in'+ '_'+df1_set_check_name+'_'+Column_name
    value = list(set(df2_set_check[Column_name].unique()) - set(df1_set_check[Column_name].unique()))
    set_diff_2[col_name] = value
    
    st.toast('Working on the set Differences on the Data Frame : 3/3 ')
    col_name = 'Common_In'+'_'+ df1_set_check_name +'_'+'and'+ '_'+df2_set_check_name+'_'+Column_name
    value = list(set(df1_set_check[Column_name].unique()) & set(df2_set_check[Column_name].unique()))
    set_diff_3[col_name] = value
    
    Df_Differences = pd.concat([set_diff_1,set_diff_2,set_diff_3],axis =1)
    
    # Clear Temp Files
    set_diff_1 = pd.DataFrame()
    set_diff_2 = pd.DataFrame()
    set_diff_3 = pd.DataFrame()
    
    return Df_Differences

# =========================================================================================================================================================================================
# Columnar Tabs Initializations
# -----------------------------
Products, Locations, Sales, Stocks, Promotions, Prices  = st.tabs(["Product", "Location", "Sales", "Stocks", "Promotions", "Prices" ])
# ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# Products Tab
# ------------
with Products:

    if products_file is None :
        #st.write(':red[Product File is not uploaded]') 
        st.error('Product File is not uploaded')
    else:
        if products_file.type == 'text/csv' :
            Prod_init_upload = pd.read_csv(products_file,encoding = 'latin-1', delimiter=selected_symbol)
        elif products_file.type == 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' :
            Prod_init_upload = pd.read_excel(products_file)
        elif products_file.type == 'application/octet-stream':
            Prod_init_upload = pd.read_parquet(products_file,engine = "pyarrow")
        else:
            st.write('Uploaded File not in accepted Format')

        st.subheader('Uploaded Products File')
        st.write(Prod_init_upload.head())
        st.write('Columns of Uploaded Products File',tuple(Prod_init_upload.columns))
            
        def prod_rename_callback():
            st.session_state.df_prod = Prod_init_upload
            st.session_state.prod_rename_button = True
            #st.session_state.prod_subselect_button = True

        def prod_subselect_callback():
            st.session_state.df_prod_subselect = st.session_state.df_prod
            st.session_state.prod_rename_button = True
            st.session_state.prod_subselect_button = True
        
        default_df_Prod = pd.DataFrame({'ProductID':[],
                                    'Name':[],
                                    'CategoryID':[],
                                    'CategoryName':[],
                                    'SubCategoryID':[],
                                    'SubCategoryName':[],
                                    'SubSubCategoryID':[],
                                    'SubSubCategoryName':[],
                                    'SubSubSubCategoryID':[],
                                    'SubSubSubCategoryName':[],
                                    'SubSubSubSubCategoryID':[],
                                    'SubSubSubSubCategoryName':[],
                                    'UnitID':[],
                                    'BrandID':[],
                                    'BrandName':[],
                                    'BrandType':[],
                                    'Dummy_Field':[]
                                    })
        
        st.write('Product File Input Schema: ',tuple(default_df_Prod.columns))
        
        # Rename Input Data Frame's Fields to Default
        # -------------------------------------------
        with st.expander("Rename"):
            with st.form(key="prod_rename_form"):
                    
                st.session_state.cols = st.multiselect('select columns:', Prod_init_upload.columns,default=[])
                st.session_state.new_cols = st.multiselect('select rename_cols', default_df_Prod.columns,default=[])
                prod_rename_button = st.form_submit_button(label='Rename',on_click = prod_rename_callback())
                
                
                if prod_rename_button or st.session_state.prod_rename_button:
                    for indx in range(len(st.session_state.cols)):
                        st.write(st.session_state.cols[indx]," - ",st.session_state.new_cols[indx])
                        st.session_state.df_prod = st.session_state.df_prod.rename(columns={st.session_state.cols[indx]: st.session_state.new_cols[indx]})
                        
            st.write(st.session_state.df_prod.head())    

        # Subselect desired fields from input Data Frame
        # ---------------------------------------------
        st.session_state.df_prod_subselect = st.session_state.df_prod   
        with st.expander("Subselect_Products"):   
            with st.form(key="prod_sub_select_form"):
                
                st.session_state.prod_selected_cols = st.multiselect('select columns:', st.session_state.df_prod_subselect.columns,default=[])
                
                prod_subselect_button = st.form_submit_button(label='Subselect',on_click = prod_subselect_callback())
                
                if prod_subselect_button or st.session_state.prod_subselect_button: 
                    st.write(st.session_state.prod_selected_cols)
                    st.session_state.df_prod_subselect = st.session_state.df_prod_subselect[st.session_state.prod_selected_cols]

        # Type Casting the Input DataFrame
        # --------------------------------
        if (st.session_state.df_prod_subselect.empty == True) | ('ProductID' not in (st.session_state.df_prod_subselect)) | ('UnitID' not in (st.session_state.df_prod_subselect)) :   
            st.write('Subselection is empty or is missing Mandatory Field(s)') 
        else:
            st.write(st.session_state.df_prod_subselect.head())
            st.session_state.df_prod_subselect = st.session_state.df_prod_subselect.astype('string')            

            # Statistics of Input Data Frame
            # ------------------------------
            st.session_state.df_prod_info = st.session_state.df_prod_subselect
            with st.expander("Product Statistics"):
                
                st.session_state.df_prod_info = pd.concat([st.session_state.df_prod_info,default_df_Prod],axis = 0)    
                st.write(st.session_state.df_prod_info.head())
                
                col1,col2,col3,col4,col5 = st.columns(5)
                col1.metric(label="Product_Dateframe_Shape", value=st.session_state.df_prod_info.shape[0],delta = st.session_state.df_prod_info.shape[1])
                col2.metric(label="ProductID_Total_Count", value = st.session_state.df_prod_info['ProductID'].count())
                col3.metric(label="ProductID_Unique_Count", value = st.session_state.df_prod_info['ProductID'].nunique())
                col4.metric(label="ProductName_Unique_Count", value = st.session_state.df_prod_info['Name'].nunique())
                
                col5,col6,col7,col8,col9 = st.columns(5)
                col5.metric(label="CategoryID_nunique", value = st.session_state.df_prod_info['CategoryID'].nunique())
                col6.metric(label="SubCategoryID_nunique", value = st.session_state.df_prod_info['SubCategoryID'].nunique())
                col7.metric(label="SubSubCategoryID_nunique", value = st.session_state.df_prod_info['SubSubCategoryID'].nunique())
                col8.metric(label="SubSubSubCategoryID_nunique", value = st.session_state.df_prod_info['SubSubSubCategoryID'].nunique())
                col9.metric(label="SubSubSubSubCategoryID_nunique", value = st.session_state.df_prod_info['SubSubSubSubCategoryID'].nunique())   

                col10,col11,col12,col13,col14 = st.columns(5)
                col10.metric(label="CategoryName_nunique", value = st.session_state.df_prod_info['CategoryName'].nunique())
                col11.metric(label="SubCategoryName_nunique", value = st.session_state.df_prod_info['SubCategoryName'].nunique())
                col12.metric(label="SubSubCategoryName_nunique", value = st.session_state.df_prod_info['SubSubCategoryName'].nunique())
                col13.metric(label="SubSubSubCategoryName_nunique", value = st.session_state.df_prod_info['SubSubSubCategoryName'].nunique())
                col14.metric(label="SubSubSubSubCategoryName_nunique", value = st.session_state.df_prod_info['SubSubSubSubCategoryName'].nunique())         

            # Exceptions of Input DataFrame
            # -----------------------------
            st.subheader('Exceptions')

            # Null Checks for Input Data Frame
            # --------------------------------
            with st.expander("Null Checks"):
                ip_DataFrame_for_null_check = st.session_state.df_prod_subselect
                op_DataFrame_for_null_check = pd.DataFrame()
                op_DataFrame_for_null_check = check_null_Agg(ip_DataFrame_for_null_check,op_DataFrame_for_null_check)
                # Summary Dataframe for display
                op_DataFrame_for_null_check_summary=op_DataFrame_for_null_check[op_DataFrame_for_null_check['Null_agg']>0]
                
                if (op_DataFrame_for_null_check_summary.empty == True):
                    #st.write('No Nulls found in the DataFrame')
                    st.success('No Nulls found in the DataFrame', icon="✅")
                else:
                    st.write(op_DataFrame_for_null_check_summary)
                    st.write('Null Exception Records # :',op_DataFrame_for_null_check_summary.shape[0],'Null Exception Columns # :',op_DataFrame_for_null_check_summary.shape[1]-st.session_state.df_prod_info.shape[1])    

            # Duplicate Checks for Input Data Frame
            # -------------------------------------
            with st.expander("Duplicate Checks"):
                
                ip_DataFrame_for_dup_check = st.session_state.df_prod_subselect
                if ip_DataFrame_for_dup_check.empty == False :
                    op_DataFrame_for_dup_check = pd.DataFrame()
                    KeyField = 'ProductID'
                    op_DataFrame_for_dup_check = row_find_duplicates(ip_DataFrame_for_dup_check,op_DataFrame_for_dup_check,KeyField)
                    op_DataFrame_for_dup_check_summary = op_DataFrame_for_dup_check[(op_DataFrame_for_dup_check['KeyField_is_Dup']>0) | (op_DataFrame_for_dup_check['Row_is_Dup']>0)]
                    if (op_DataFrame_for_dup_check_summary.empty == True):
                        #st.write('No Duplicates found in the DataFrame')
                        st.success('No Duplicates found in the DataFrame', icon="✅")

                    else:
                        st.write(op_DataFrame_for_dup_check_summary)
                        st.write('Duplicate Exception Records:',op_DataFrame_for_dup_check_summary.shape[0],'Duplicate Exception Columns :',op_DataFrame_for_dup_check_summary.shape[1]-st.session_state.df_prod_info.shape[1])

            # Hierarchy Checks for Input Data Frame
            # -------------------------------------
            with st.expander("Hierarchy Checks"):

                ip_DataFrame_for_Hierarchy_check = st.session_state.df_prod_subselect
                op_DataFrame_for_Hierarchy_check = pd.DataFrame()
                hierarchy_list = ['CategoryID','SubCategoryID','SubSubCategoryID','SubSubSubCategoryID','SubSubSubSubCategoryID']

                op_DataFrame_for_Hierarchy_check = hierarchy_check(ip_DataFrame_for_Hierarchy_check,op_DataFrame_for_Hierarchy_check,hierarchy_list)
                
                op_DataFrame_for_Hierarchy_check_summary = pd.DataFrame()
                op_DataFrame_for_Hierarchy_check_summary = hierarchy_check_summary(ip_DataFrame_for_Hierarchy_check,op_DataFrame_for_Hierarchy_check_summary,hierarchy_list)

                if (op_DataFrame_for_Hierarchy_check_summary.empty == True):
                    #st.write('No Hierarchy discepencies found in the DataFrame')
                    st.success('No Hierarchy discepencies found in the DataFrame', icon="✅")
                else:
                    st.write(op_DataFrame_for_Hierarchy_check_summary)
                    st.write('Hierarchy Exception Records:',op_DataFrame_for_Hierarchy_check_summary.shape[0])
            
            # 1-1 Mapping Checks for Input Data Frame
            # -------------------------------------
            with st.expander("1-1 Mapping Checks"):
                ip_DataFrame_for_Mappings_check = st.session_state.df_prod_subselect
                op_DataFrame_for_Mappings_check = pd.DataFrame()
                
                Mapping_list = [['ProductID','Name'],['CategoryID','CategoryName'],['SubCategoryID','SubCategoryName'],['SubSubCategoryID','SubSubCategoryName'],['SubSubSubCategoryID','SubSubSubCategoryName'],['SubSubSubSubCategoryID','SubSubSubSubCategoryName']]
                op_DataFrame_for_Mappings_check = mapping_check_exhaustive_set(ip_DataFrame_for_Mappings_check,op_DataFrame_for_Mappings_check,Mapping_list)

                op_DataFrame_for_Mappings_check_summary = pd.DataFrame()
                op_DataFrame_for_Mappings_check_summary = mapping_check_summary(ip_DataFrame_for_Mappings_check,op_DataFrame_for_Mappings_check_summary,Mapping_list)
                
                if (op_DataFrame_for_Mappings_check_summary.empty == True):
                    #st.write('No Mapping discepencies found in the DataFrame')
                    st.success('No Mapping discepencies found in the DataFrame', icon="✅")
                else:
                    st.write(op_DataFrame_for_Mappings_check_summary)
                st.write('Mapping Exception Records # :',op_DataFrame_for_Mappings_check_summary.shape[0])    

            # unit ID Checks for Input Data Frame
            # -------------------------------------
            with st.expander("Unit ID Checks"):
                if ('UnitID') in(st.session_state.df_prod_subselect.columns):
                    ip_DataFrame_for_UnitID_check = st.session_state.df_prod_subselect
                    UnitID_default_list = ['EA','UN','KG','PCS']
                    op_DataFrame_for_UnitID_check = ip_DataFrame_for_UnitID_check.copy(deep = True)
                    op_DataFrame_for_UnitID_check['UnitID_Error_Check'] = np.where(ip_DataFrame_for_UnitID_check['UnitID'].isin(UnitID_default_list),0,1)
                    op_DataFrame_for_UnitID_check_summary = op_DataFrame_for_UnitID_check[op_DataFrame_for_UnitID_check['UnitID_Error_Check']==1]
                    if (op_DataFrame_for_UnitID_check_summary.empty == True):
                        #st.write('No UnitID mismatch found in the DataFrame')
                        st.success('No UnitID mismatch found in the DataFrame', icon="✅")
                    else:
                        st.write(op_DataFrame_for_UnitID_check_summary)
                else:
                    st.write('Unit ID not in Subselect')
            

            # Visualizations for Input Data Frame
            # -------------------------------------
            st.subheader('Visualizations')
            with st.expander("Visualizations"):   
                # Null Checks
                st.write('Nulls Check')

                if 'ProductID_null' in op_DataFrame_for_null_check_summary.columns :
                    prod_null_var =  op_DataFrame_for_null_check_summary['ProductID_null'].sum()
                else : 
                    prod_null_var = 0

                df_null_visual_rows = [['Total_Records',st.session_state.df_prod_info['ProductID'].count() ],
                                #['Unique_KeyFields',st.session_state.df_prod_info['ProductID'].nunique()],
                                ['Total_Nulls',op_DataFrame_for_null_check_summary.shape[0]],
                                ['Nulls_in_Key_Fields',prod_null_var],
                                ['Nulls_in_Other_Fields',op_DataFrame_for_null_check_summary[op_DataFrame_for_null_check_summary['Null_agg']>1]['Null_agg'].count()]
                                ]
                df_null_visual = pd.DataFrame(df_null_visual_rows,columns = ['Category','count'])
                df_null_visual_fig = px.bar(df_null_visual, x="Category", y="count", color='Category',hover_data=["Category", "count"],height=400,title='Null Checks')
                st.write(df_null_visual_fig)

                # sun burst
                st.write('Category Mapping')
                if ('SubSubSubSubCategoryName' in st.session_state.prod_selected_cols) | ('SubSubSubCategoryName' in st.session_state.prod_selected_cols) | ('SubSubCategoryName' in st.session_state.prod_selected_cols) | ('SubCategoryName' in st.session_state.prod_selected_cols) | ('CategoryName' in st.session_state.prod_selected_cols) :

                    df_hierarchy_sunburst = st.session_state.df_prod_subselect
                    df_hierarchy_sunburst['hierarchy_count'] = 0
                    st.write('If any Hierarchial Category Names are "Nan" -  they are filled with "0s"')
                    df_hierarchy_sunburst = df_hierarchy_sunburst.fillna('0')

                    if 'SubSubSubSubCategoryName' in st.session_state.prod_selected_cols:
                        df_hierarchy_sunburst= df_hierarchy_sunburst.groupby(['CategoryName', 'SubCategoryName','SubSubCategoryName','SubSubSubCategoryName','SubSubSubSubCategoryName']).count()[["hierarchy_count"]]
                        df_hierarchy_sunburst = df_hierarchy_sunburst.reset_index()
                        df_hierarchy_sunburst_fig = px.sunburst(df_hierarchy_sunburst, path=['CategoryName', 'SubCategoryName', 'SubSubCategoryName','SubSubSubCategoryName','SubSubSubSubCategoryName'], values= pd.to_numeric(df_hierarchy_sunburst['hierarchy_count']),title='Category Mapping')
                        
                    elif 'SubSubSubCategoryName' in st.session_state.prod_selected_cols:
                        df_hierarchy_sunburst= df_hierarchy_sunburst.groupby(['CategoryName', 'SubCategoryName','SubSubCategoryName','SubSubSubCategoryName']).count()[["hierarchy_count"]]
                        df_hierarchy_sunburst = df_hierarchy_sunburst.reset_index()
                        df_hierarchy_sunburst_fig = px.sunburst(df_hierarchy_sunburst, path=['CategoryName', 'SubCategoryName', 'SubSubCategoryName','SubSubSubCategoryName'], values= pd.to_numeric(df_hierarchy_sunburst['hierarchy_count']),title='Category Mapping')
                    
                    elif 'SubSubCategoryName' in st.session_state.prod_selected_cols:
                        df_hierarchy_sunburst= df_hierarchy_sunburst.groupby(['CategoryName', 'SubCategoryName','SubSubCategoryName']).count()[["hierarchy_count"]]
                        df_hierarchy_sunburst = df_hierarchy_sunburst.reset_index()
                        df_hierarchy_sunburst_fig = px.sunburst(df_hierarchy_sunburst, path=['CategoryName', 'SubCategoryName', 'SubSubCategoryName'], values= pd.to_numeric(df_hierarchy_sunburst['hierarchy_count']),title='Category Mapping')
                        
                    elif 'SubCategoryName' in st.session_state.prod_selected_cols:
                        df_hierarchy_sunburst= df_hierarchy_sunburst.groupby(['CategoryName', 'SubCategoryName']).count()[["hierarchy_count"]]
                        df_hierarchy_sunburst = df_hierarchy_sunburst.reset_index()
                        df_hierarchy_sunburst_fig = px.sunburst(df_hierarchy_sunburst, path=['CategoryName', 'SubCategoryName'], values= pd.to_numeric(df_hierarchy_sunburst['hierarchy_count']),title='Category Mapping')

                    elif 'CategoryName' in st.session_state.prod_selected_cols:
                        df_hierarchy_sunburst= df_hierarchy_sunburst.groupby(['CategoryName']).count()[["hierarchy_count"]]
                        df_hierarchy_sunburst = df_hierarchy_sunburst.reset_index()
                        df_hierarchy_sunburst_fig = px.sunburst(df_hierarchy_sunburst, path=['CategoryName'], values= pd.to_numeric(df_hierarchy_sunburst['hierarchy_count']),title='Category Mapping')

                    df_hierarchy_sunburst_fig.update_traces(textinfo="label+percent parent")
                    df_hierarchy_sunburst_fig.update_layout(
                        autosize=False,
                        height=800,
                        width=800
                    )    
                    st.write(df_hierarchy_sunburst_fig)
                    
                else:
                    st.write('Category Mappings not selected for visualization')

            # Extract Exceptions for Input Data Frame
            # -------------------------------------   
            st.subheader('Extract Exceptions')
            with st.expander("Download Exceptions"):
                
                prod_exceptions = st.session_state.df_prod_subselect.merge(op_DataFrame_for_null_check,on=st.session_state.prod_selected_cols).merge(op_DataFrame_for_dup_check,on=st.session_state.prod_selected_cols ).merge(op_DataFrame_for_Hierarchy_check,on=st.session_state.prod_selected_cols ).merge(op_DataFrame_for_Mappings_check,on=st.session_state.prod_selected_cols ).merge(op_DataFrame_for_UnitID_check,on=st.session_state.prod_selected_cols)
                prod_exceptions = prod_exceptions.drop_duplicates()

                op_extension = 'xlsx'
                output = BytesIO()
                writer = pd.ExcelWriter(output, engine='xlsxwriter')

                prod_data = [['ProductID_Total_Count',st.session_state.df_prod_info['ProductID'].count() ], 
                            ['ProductID_Unique_Count', st.session_state.df_prod_info['ProductID'].nunique()], 
                            ['ProductName_Unique_Count', st.session_state.df_prod_info['Name'].nunique()],
                            ['CategoryID_nunique', st.session_state.df_prod_info['CategoryID'].nunique()],
                            ['CategoryName_nunique',st.session_state.df_prod_info['CategoryName'].nunique()],
                            ['SubCategoryID_nunique', st.session_state.df_prod_info['SubCategoryID'].nunique()],
                            ['SubCategoryName_nunique',st.session_state.df_prod_info['SubCategoryName'].nunique()],
                            ['SubSubCategoryID_nunique',st.session_state.df_prod_info['SubSubCategoryID'].nunique() ],
                            ['SubSubCategoryName_nunique',st.session_state.df_prod_info['SubSubCategoryName'].nunique()],
                            ['SubSubSubCategoryID_nunique', st.session_state.df_prod_info['SubSubSubCategoryID'].nunique()],
                            ['SubSubSubCategoryName_nunique',st.session_state.df_prod_info['SubSubSubCategoryName'].nunique()],
                            ['SubSubSubSubCategoryID_nunique',st.session_state.df_prod_info['SubSubSubSubCategoryID'].nunique()],
                            ['SubSubSubSubCategoryName_nunique',st.session_state.df_prod_info['SubSubSubSubCategoryName'].nunique()],
                            ['UnitID_nunique',st.session_state.df_prod_info['UnitID'].nunique()],

                            ['# Nulls in DataFrame' , op_DataFrame_for_null_check_summary.shape[0]],
                            ['# Duplicates in DataFrame' , op_DataFrame_for_dup_check_summary.shape[0]],
                            ['# Hierarchy Issues in DataFrame' , op_DataFrame_for_Hierarchy_check_summary.shape[0]],
                            ['# Mapping Issues in DataFrame' , op_DataFrame_for_Mappings_check_summary.shape[0]],
                            ]

                            
                prod_summary = pd.DataFrame(prod_data, columns=['Description', 'value'])
                prod_summary.to_excel(writer, index=False, sheet_name='Product_Stats')

                if  (op_DataFrame_for_null_check_summary.empty == False):
                    op_DataFrame_for_null_check_summary.to_excel(writer, index=False, sheet_name='Nulls')
                
                if (op_DataFrame_for_dup_check_summary.empty == False):
                    op_DataFrame_for_dup_check_summary.to_excel(writer, index=False, sheet_name='Duplicates')
                
                if (op_DataFrame_for_Hierarchy_check_summary.empty == False):
                    op_DataFrame_for_Hierarchy_check_summary.to_excel(writer, index=False, sheet_name='Hierarchy')
                
                if (op_DataFrame_for_Mappings_check_summary.empty == False):
                    op_DataFrame_for_Mappings_check_summary.to_excel(writer, index=False, sheet_name='1_1_Mapping')
                
                prod_exceptions.to_excel(writer, index=False, sheet_name='All_Exceptions')
                writer.close()
                prod_exceptions_download = output.getvalue()
                st.download_button(
                            label="Download All Products Exceptions",
                            data = prod_exceptions_download,
                            file_name= 'Products_Exceptions.xlsx',
                        )

# ============================================================================================================================================
# Locations Tab
# ------------
with Locations:

    if locations_file is None :
        #st.write(':red[Location File is not uploaded]') 
        st.error('Location File is not uploaded')
    else:
        if locations_file.type == 'text/csv' :
            Loc_init_upload = pd.read_csv(locations_file,encoding = 'latin-1', delimiter=selected_symbol)
        elif locations_file.type == 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' :
            Loc_init_upload = pd.read_excel(locations_file)
        elif locations_file.type == 'application/octet-stream':
            Loc_init_upload = pd.read_parquet(locations_file,engine = "pyarrow")
        else :
            st.write('Uploaded File not in accepted Format')
   
        st.subheader('Uploaded  File')
        st.write(Loc_init_upload.head())
        st.write('Columns of Location File Uploaded \n',tuple(Loc_init_upload.columns))

        def loc_rename_callback():
            st.session_state.df_loc = Loc_init_upload
            st.session_state.loc_rename_button = True
            st.session_state.loc_subselect_button = True

        def loc_subselect_callback():
            st.session_state.df_loc_subselect = st.session_state.df_loc
            st.session_state.loc_rename_button = True
            st.session_state.loc_subselect_button = True
              
        default_df_loc = pd.DataFrame({'LocationID':[],
                                    'Name':[],
                                    'ActiveFrom':[],
                                    'ActiveUpTo':[],
                                    'Type':[],
                                    'PostalCode':[],
                                    'City':[],
                                    'Country':[],
                                    'Region':[],
                                    'SubRegion':[],
                                    'Latitude':[],
                                    'Longitude':[],
                                    'StorageArea':[],
                                    'SalesArea':[],
                                    'ParkingCapacity':[],
                                    'Brand':[],
                                    'Format':[],
                                    })
        
        st.write('Standardized Location DataFrame Columns : \n',tuple(default_df_loc.columns))
        
        # Rename Input Data Frame's Fields to Default
        # -------------------------------------------
        with st.expander("Rename_Location"):
            with st.form(key="loc_rename_form"):
                    
                st.session_state.loc_cols = st.multiselect('select columns:', Loc_init_upload.columns,default=[])
                st.session_state.loc_new_cols = st.multiselect('select rename_cols', default_df_loc.columns,default=[])
                loc_rename_button = st.form_submit_button(label='Rename',on_click = loc_rename_callback())
                
                if loc_rename_button or st.session_state.loc_rename_button:
                    for indx in range(len(st.session_state.loc_cols)):
                        st.write(st.session_state.loc_cols[indx]," - ",st.session_state.loc_new_cols[indx])
                        st.session_state.df_loc = st.session_state.df_loc.rename(columns={st.session_state.loc_cols[indx]: st.session_state.loc_new_cols[indx]})
                        
            st.write(st.session_state.df_loc.head())            
        
        # Subselect desired fields from input Data Frame
        # ----------------------------------------------
        st.session_state.df_loc_subselect = st.session_state.df_loc  
        with st.expander("Subselect_Location"):     
            with st.form(key="loc_sub_select_form"):
                
                st.session_state.loc_selected_cols = st.multiselect('select columns:', st.session_state.df_loc_subselect.columns,default=[])
                
                loc_subselect_button = st.form_submit_button(label='Subselect',on_click = loc_subselect_callback())
                
                if loc_subselect_button or st.session_state.loc_subselect_button:
                    st.write(st.session_state.loc_selected_cols)
                    st.session_state.df_loc_subselect = st.session_state.df_loc_subselect[st.session_state.loc_selected_cols]
        
        # Type Casting the Input DataFrame
        # --------------------------------
        if (st.session_state.df_loc_subselect.empty == True) | ('LocationID' not in (st.session_state.df_loc_subselect))  :   
            st.write('Subselection is empty or is missing Mandatory Field(s)') 
        else:
            st.session_state.df_loc_subselect = st.session_state.df_loc_subselect.astype('string')

            if ('Latitude' in  st.session_state.df_loc_subselect.columns) & ('Longitude' in  st.session_state.df_loc_subselect.columns) :
                st.session_state.df_loc_subselect['Latitude'] = st.session_state.df_loc_subselect['Latitude'].astype('Float64')
                st.session_state.df_loc_subselect['Longitude'] = st.session_state.df_loc_subselect['Longitude'].astype('Float64')
        
            if ('ActiveFrom' in  st.session_state.df_loc_subselect.columns) & ('ActiveUpTo' in  st.session_state.df_loc_subselect.columns):    
                st.session_state.df_loc_subselect['ActiveFrom'] = pd.to_datetime(st.session_state.df_loc_subselect['ActiveFrom'])
                st.session_state.df_loc_subselect['ActiveFrom'] = st.session_state.df_loc_subselect['ActiveFrom'].dt.strftime('%Y/%m/%d')
                
                st.session_state.df_loc_subselect['ActiveUpTo'] = pd.to_datetime(st.session_state.df_loc_subselect['ActiveUpTo'])
                st.session_state.df_loc_subselect['ActiveUpTo'] = st.session_state.df_loc_subselect['ActiveUpTo'].dt.strftime('%Y/%m/%d')
                #st.write('Defaulted Active From and ActiveUpTo date fields to YYYY/MM/DD Format')
                st.info('Defaulted Active From and ActiveUpTo date fields to YYYY/MM/DD Format')

            st.write(st.session_state.df_loc_subselect.head())
        
            # Statistics of Input Data Frame
            # ------------------------------
            st.session_state.df_loc_info = st.session_state.df_loc_subselect                         
            with st.expander("Location Stats"):
                
                st.session_state.df_loc_info = pd.concat([st.session_state.df_loc_info,default_df_loc],axis = 0)
                st.write(st.session_state.df_loc_info.head())
                
                col1,col2,col3,col4,col5 = st.columns(5)
                
                col1.metric(label="Location_Dateframe_Shape", value=st.session_state.df_loc_info.shape[0],delta = st.session_state.df_loc_info.shape[1])
                        
                col2.metric(label="LocationID_Total_Count", value=st.session_state.df_loc_info['LocationID'].count())
                col3.metric(label="LocationID_Unique_Count", value=st.session_state.df_loc_info['LocationID'].nunique())
                col4.metric(label="LocationName_Unique_Count", value=st.session_state.df_loc_info['Name'].nunique())
                
                col6,col7,col8,col9 = st.columns(4)
                
                col6.metric(label="City_nunique", value=st.session_state.df_loc_info['City'].nunique())
                col7.metric(label="SubRegion_nunique", value=st.session_state.df_loc_info['SubRegion'].nunique())
                col8.metric(label="Region_nunique", value=st.session_state.df_loc_info['Region'].nunique())
                col9.metric(label="Country_nunique", value=st.session_state.df_loc_info['Country'].nunique())   

                col10,col11,col12,col13 = st.columns(4)
                col10.metric(label="Type_nunique", value=st.session_state.df_loc_info['Type'].nunique())
                col11.metric(label="Format_nunique", value=st.session_state.df_loc_info['Format'].nunique())
                col12.metric(label="Latitudes_nunique", value=st.session_state.df_loc_info['Latitude'].nunique())
                col13.metric(label="Longitudes_nunique", value=st.session_state.df_loc_info['Longitude'].nunique())

                #calculating Total number of unique ProductID-LocationID combinations
                unique_product_ids = st.session_state.df_prod_info['ProductID'].nunique()
                unique_location_ids = st.session_state.df_loc_subselect['LocationID'].nunique()
                unique_PL_combinations = unique_product_ids * unique_location_ids

                st.write("Total number of unique ProductID-LocationID combinations in Proudcts and Locations Files:", unique_PL_combinations)

            # Exceptions of Input DataFrame
            # ------------------------------
            st.subheader('Exceptions')
            # Null Checks for Input Data Frame
            # --------------------------------
            with st.expander("Null Checks"):
                ip_DataFrame_for_null_check = st.session_state.df_loc_subselect
                op_DataFrame_for_null_check = pd.DataFrame()
                op_DataFrame_for_null_check = check_null_Agg(ip_DataFrame_for_null_check,op_DataFrame_for_null_check)
    
                op_DataFrame_for_null_check_summary=op_DataFrame_for_null_check[op_DataFrame_for_null_check['Null_agg']>0]
                
                if (op_DataFrame_for_null_check_summary.empty == True):
                    #st.write('No Nulls found in the DataFrame')
                    st.success('No Nulls found in the DataFrame', icon="✅")
                else:
                    st.write(op_DataFrame_for_null_check_summary)
                    st.write('Null Exception Records # :',op_DataFrame_for_null_check_summary.shape[0],'Null Exception Columns # :',op_DataFrame_for_null_check_summary.shape[1]-st.session_state.df_loc_info.shape[1])    

            # Duplicate Checks for Input Data Frame
            # -------------------------------------
            with st.expander("Duplicate Checks"):
                ip_DataFrame_for_dup_check = st.session_state.df_loc_subselect
                if ip_DataFrame_for_dup_check.empty == False :
                    op_DataFrame_for_dup_check = pd.DataFrame()
                    KeyField = 'LocationID'
                    op_DataFrame_for_dup_check = row_find_duplicates(ip_DataFrame_for_dup_check,op_DataFrame_for_dup_check,KeyField)
                    op_DataFrame_for_dup_check_summary = op_DataFrame_for_dup_check[(op_DataFrame_for_dup_check['KeyField_is_Dup']>0) | (op_DataFrame_for_dup_check['Row_is_Dup']>0)]
                    
                    if (op_DataFrame_for_dup_check_summary.empty == True):
                        #st.write('No Duplicates found in the DataFrame')
                        st.success('No Duplicates found in the DataFrame', icon="✅")
                    else:
                        st.write(op_DataFrame_for_dup_check_summary)
                        st.write('Duplicate Exception Records:',op_DataFrame_for_dup_check_summary.shape[0],'Duplicate Exception Columns :',op_DataFrame_for_dup_check_summary.shape[1]-st.session_state.df_loc_info.shape[1])

            # 1-1 Mapping Checks for Input Data Frame
            # ---------------------------------------
            with st.expander("1-1 Mapping Checks"):
                ip_DataFrame_for_Mappings_check = st.session_state.df_loc_subselect
                op_DataFrame_for_Mappings_check = pd.DataFrame()
                
                Mapping_list = [['LocationID','Name']]
                op_DataFrame_for_Mappings_check = mapping_check_exhaustive_set(ip_DataFrame_for_Mappings_check,op_DataFrame_for_Mappings_check,Mapping_list)
                
                op_DataFrame_for_Mappings_check_summary = pd.DataFrame()
                op_DataFrame_for_Mappings_check_summary = mapping_check_summary(ip_DataFrame_for_Mappings_check,op_DataFrame_for_Mappings_check_summary,Mapping_list)

                if (op_DataFrame_for_Mappings_check_summary.empty == True):
                    #st.write('No Mapping discepencies found in the DataFrame')
                    st.success('No Mapping discepencies found in the DataFrame', icon="✅")
                else:
                    st.write(op_DataFrame_for_Mappings_check_summary)
                    st.write('Mapping Exception Records # :',op_DataFrame_for_Mappings_check_summary.shape[0],'Mapping Exception Columns # :',op_DataFrame_for_Mappings_check_summary.shape[1])

            # Visualizations for Input Data Frame
            df_loc_visual = st.session_state.df_loc_subselect
            with st.expander("Visualizations"):
                
            # Lat Long in Map
                if ('Latitude' in st.session_state.df_loc_subselect.columns) & ('Longitude' in st.session_state.df_loc_subselect.columns):
                    st.write('Locations Info on Map')
                    df_loc_visual['Latitude'] = df_loc_visual['Latitude'].fillna(0.00)
                    df_loc_visual['Longitude'] = df_loc_visual['Longitude'].fillna(0.00)
                    st.write('Fill Nulls as 0s for Lat Long')

                    df_loc_visual['Latitude'] = df_loc_visual['Latitude'].astype(float)
                    df_loc_visual['Longitude'] = df_loc_visual['Longitude'].astype(float)

                    df_loc_visual_fig = px.scatter_mapbox(df_loc_visual, lat="Latitude", lon="Longitude", hover_name="LocationID", hover_data=["Name", "LocationID"],
                        color_discrete_sequence=["peru"], zoom=3, height=600, width = 1400)
                    df_loc_visual_fig.update_layout(mapbox_style="open-street-map")
                    df_loc_visual_fig.update_layout(margin={"r":0,"t":0,"l":0,"b":0})
                    st.write(df_loc_visual_fig)
                     
            # Null Checks
                if 'LocationID_null' in op_DataFrame_for_null_check_summary.columns:
                    loc_null_var =  op_DataFrame_for_null_check_summary['LocationID_null'].sum()
                else : 
                    loc_null_var = 0

                df_null_visual_rows = [['Total_Records',st.session_state.df_loc_info['LocationID'].count() ],
                                ['Total_Nulls',op_DataFrame_for_null_check_summary.shape[0]],
                                ['Nulls_in_Key_Fields',loc_null_var],
                                ['Nulls_in_Other_Fields',op_DataFrame_for_null_check_summary[op_DataFrame_for_null_check_summary['Null_agg']>1]['Null_agg'].count()]
                                ]
                df_null_visual = pd.DataFrame(df_null_visual_rows,columns = ['Category','count'])
                df_null_visual_fig = px.bar(df_null_visual, x="Category", y="count", color='Category',hover_data=["Category", "count"],height=400,title='Null Checks')
                st.write(df_null_visual_fig)

            # Sun Burst hierarchy Check
                st.write('Category Mapping')
                if ('Country' in st.session_state.loc_selected_cols) | ('City' in st.session_state.loc_selected_cols) | ('Region' in st.session_state.loc_selected_cols) | ('SubRegion' in st.session_state.loc_selected_cols) :
                    df_hierarchy_sunburst = st.session_state.df_loc_subselect
                    df_hierarchy_sunburst['hierarchy_count'] = 0
                    st.write('If any Hierarchial Category Names are "Nan" -  they are filled with "0s"')
                    df_hierarchy_sunburst = df_hierarchy_sunburst.fillna('0')

                    if 'SubRegion' in st.session_state.loc_selected_cols:
                        df_hierarchy_sunburst= df_hierarchy_sunburst.groupby(['Country', 'City','Region','SubRegion']).count()[["hierarchy_count"]]
                        df_hierarchy_sunburst = df_hierarchy_sunburst.reset_index()
                        df_hierarchy_sunburst_fig = px.sunburst(df_hierarchy_sunburst, path=['Country', 'City', 'Region','SubRegion'], values= pd.to_numeric(df_hierarchy_sunburst['hierarchy_count']),title='Category Mapping')
                        

                    elif 'Region' in st.session_state.loc_selected_cols:
                        df_hierarchy_sunburst= df_hierarchy_sunburst.groupby(['Country', 'City','Region']).count()[["hierarchy_count"]]
                        df_hierarchy_sunburst = df_hierarchy_sunburst.reset_index()
                        df_hierarchy_sunburst_fig = px.sunburst(df_hierarchy_sunburst, path=['Country', 'City', 'Region'], values= pd.to_numeric(df_hierarchy_sunburst['hierarchy_count']),title='Category Mapping')
                        
                    
                    elif 'City' in st.session_state.loc_selected_cols:
                        df_hierarchy_sunburst= df_hierarchy_sunburst.groupby(['Country', 'City']).count()[["hierarchy_count"]]
                        df_hierarchy_sunburst = df_hierarchy_sunburst.reset_index()
                        df_hierarchy_sunburst_fig = px.sunburst(df_hierarchy_sunburst, path=['Country', 'City'], values= pd.to_numeric(df_hierarchy_sunburst['hierarchy_count']),title='Category Mapping')
                        
                    df_hierarchy_sunburst_fig.update_traces(textinfo="label+percent parent")
                    df_hierarchy_sunburst_fig.update_layout(
                        autosize=False,
                        height=800,
                        width=800
                    )
                    st.write(df_hierarchy_sunburst_fig)
                else:
                 st.write('Category Mapping not selected for visualization')
                
            # Extract Exceptions for Input Data Frame
            st.subheader('Extract Exceptions')
            with st.expander("Download Exceptions"):

                loc_exceptions = st.session_state.df_loc_subselect.merge(op_DataFrame_for_null_check,on=st.session_state.loc_selected_cols).merge(op_DataFrame_for_dup_check,on=st.session_state.loc_selected_cols ).merge(op_DataFrame_for_Mappings_check,on=st.session_state.loc_selected_cols )
                loc_exceptions = loc_exceptions.drop_duplicates()

                op_extension = 'xlsx'
                output = BytesIO()
                writer = pd.ExcelWriter(output, engine='xlsxwriter')

                loc_data = [['LocationID_Total_Count',st.session_state.df_loc_info['LocationID'].count() ], 
                            ['LocationID_Unique_Count', st.session_state.df_loc_info['LocationID'].nunique()], 
                            ['LocationName_Unique_Count', st.session_state.df_loc_info['Name'].nunique()],
                            ['City_nunique', st.session_state.df_loc_info['City'].nunique()],
                            ['SubRegion_nunique',st.session_state.df_loc_info['SubRegion'].nunique()],
                            ['Region_nunique', st.session_state.df_loc_info['Region'].nunique()],
                            ['Country_nunique',st.session_state.df_loc_info['Country'].nunique()],
                            ['Type_nunique',st.session_state.df_loc_info['Type'].nunique() ],
                            ['Format_nunique',st.session_state.df_loc_info['Format'].nunique()],
                            ['Latitude_nunique', st.session_state.df_loc_info['Latitude'].nunique()],
                            ['Longitude_nunique',st.session_state.df_loc_info['Longitude'].nunique()],
                            
                            ['# Nulls in DataDrame',op_DataFrame_for_null_check_summary.shape[0]],
                            ['# Duplicates in DataDrame',op_DataFrame_for_dup_check_summary.shape[0]],
                            ['Mapping Issues in DataFrame',op_DataFrame_for_Mappings_check_summary.shape[0]],
                            ]
                loc_summary = pd.DataFrame(loc_data, columns=['Description', 'value'])

                loc_summary.to_excel(writer, index=False, sheet_name='Location_Stats')

                if  (op_DataFrame_for_null_check_summary.empty == False):
                    op_DataFrame_for_null_check_summary.to_excel(writer, index=False, sheet_name='Nulls')
                
                if (op_DataFrame_for_dup_check_summary.empty == False):
                    op_DataFrame_for_dup_check_summary.to_excel(writer, index=False, sheet_name='Duplicates')
                
                if (op_DataFrame_for_Mappings_check_summary.empty == False):
                    op_DataFrame_for_Mappings_check_summary.to_excel(writer, index=False, sheet_name='1_1_Mapping')
                
                loc_exceptions.to_excel(writer, index=False, sheet_name='All_Exceptions')
                
                writer.close()
                loc_exceptions_download = output.getvalue()
                st.download_button(
                            label="Download All Location Exceptions",
                            data = loc_exceptions_download,
                            file_name= 'Locations_Exceptions.xlsx',
                        )

# ============================================================================================================================================                                    
# Sales Tab
# ---------
with Sales:
    st.info('Pre Requisites : Products , Locations')
    if sales_file is None :  
        st.error('Sales File is not uploaded')
        
    else:
        if sales_file.type == 'text/csv' :
            Sales_init_upload = pd.read_csv(sales_file,encoding = 'latin-1', delimiter=selected_symbol)
        elif sales_file.type == 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' :
            Sales_init_upload = pd.read_excel(sales_file)
        elif sales_file.type == 'application/octet-stream':
            Sales_init_upload = pd.read_parquet(sales_file,engine = "pyarrow")
        else :
            st.write('Uploaded File not in accepted Format')

        st.subheader('Uploaded File')
        st.write(Sales_init_upload.head())
        st.write('Columns of Location File Uploaded \n',tuple(Sales_init_upload.columns))
    
        def sales_rename_callback():
            st.session_state.df_sales = Sales_init_upload
            st.session_state.sales_rename_button = True
            st.session_state.sales_subselect_button = True

        def sales_subselect_callback():
            st.session_state.df_sales_subselect = st.session_state.df_sales
            st.session_state.sales_rename_button = True
            st.session_state.sales_subselect_button = True
        
        default_df_sales = pd.DataFrame({'ProductID':[],
                                    'Name':[],
                                    'LocationID':[],
                                    'LocationName':[],
                                    'ValidDay':[],       
                                    'Quantity':[],
                                    'Type':[],
                                    'Turnover':[],
                                    'UnitID':[],
                                    'Currency':[],
                                    })
        
        st.write('Standardized Sales DataFrame Columns : \n',tuple(default_df_sales.columns))
        
        # Rename Input Data Frame's Fields to Default
        # -------------------------------------------
        with st.expander("Rename_Sales"):
            with st.form(key="sales_rename_form"):
                    
                st.session_state.sales_cols = st.multiselect('select columns:', Sales_init_upload.columns,default=[])
                st.session_state.sales_new_cols = st.multiselect('select rename_cols', default_df_sales.columns,default=[])
                sales_rename_button = st.form_submit_button(label='Rename',on_click = sales_rename_callback())
                
                
                if sales_rename_button or st.session_state.sales_rename_button:
                    for indx in range(len(st.session_state.sales_cols)):
                        st.write(st.session_state.sales_cols[indx]," - ",st.session_state.sales_new_cols[indx])
                        st.session_state.df_sales = st.session_state.df_sales.rename(columns={st.session_state.sales_cols[indx]: st.session_state.sales_new_cols[indx]})
                        
            st.write(st.session_state.df_sales.head())            
        

        # Subselect desired fields from input Data Frame
        # ----------------------------------------------
        st.session_state.df_sales_subselect = st.session_state.df_sales 
        with st.expander("Subselect_Sales"):   
            with st.form(key="sales_sub_select_form"):
                
                st.session_state.sales_selected_cols = st.multiselect('select columns:', st.session_state.df_sales_subselect.columns,default=[])
                
                sales_subselect_button = st.form_submit_button(label='Subselect',on_click = sales_subselect_callback())
                
                if sales_subselect_button or st.session_state.sales_subselect_button:
                    st.write(st.session_state.sales_selected_cols)
                    st.session_state.df_sales_subselect = st.session_state.df_sales_subselect[st.session_state.sales_selected_cols]

        # Type Casting the Input DataFrame
        # --------------------------------
        if (st.session_state.df_sales_subselect.empty == False):    
            st.session_state.df_sales_subselect = st.session_state.df_sales_subselect.astype('string')
            if ('Quantity' in  st.session_state.df_sales_subselect.columns) :
                st.session_state.df_sales_subselect['Quantity'] = st.session_state.df_sales_subselect['Quantity'].astype('Float64')
           
            if ('ValidDay' in  st.session_state.df_sales_subselect.columns) :    
                st.session_state.df_sales_subselect['ValidDay'] = pd.to_datetime(st.session_state.df_sales_subselect['ValidDay'])
                st.session_state.df_sales_subselect['ValidDay'] = st.session_state.df_sales_subselect['ValidDay'].dt.strftime('%Y/%m/%d')
                #st.write('Defaulted ValidDay date field to YYYY/MM/DD Format')
                st.info('Defaulted ValidDay date fields to YYYY/MM/DD Format')
                    
            st.write(st.session_state.df_sales_subselect.head())            
    
        # Statistics of Input Data Frame
        # ------------------------------
            st.session_state.df_sales_info = st.session_state.df_sales_subselect                        
            with st.expander("Sales Stats"):
                
                st.session_state.df_sales_info = pd.concat([st.session_state.df_sales_info,default_df_sales],axis = 0)
                st.write(st.session_state.df_sales_info.head())
                
                col1,col2,col3,col4,col5,col6 = st.columns(6)
                col1.metric(label="Sales_Dateframe_Shape", value=st.session_state.df_sales_info.shape[0],delta = st.session_state.df_sales_info.shape[1])
                col2.metric(label="ProductID_Total_Count", value=st.session_state.df_sales_info['ProductID'].count())
                col3.metric(label="ProductID_Unique_Count", value=st.session_state.df_sales_info['ProductID'].nunique())
                col4.metric(label="ProductName_Unique_Count", value=st.session_state.df_sales_info['Name'].nunique())
                col5.metric(label="LocationID_Unique_Count", value=st.session_state.df_sales_info['LocationID'].nunique())
                col6.metric(label="LocationName_Unique_Count", value=st.session_state.df_sales_info['LocationName'].nunique())
                
                col5,col6,col7,col8,col9,col10 = st.columns(6)
                col5.metric(label="ValidDay_min", value=st.session_state.df_sales_info['ValidDay'].min())
                col6.metric(label="ValidDay_max", value=st.session_state.df_sales_info['ValidDay'].max())
                col7.metric(label="ValidDay_nunique", value=st.session_state.df_sales_info['ValidDay'].nunique())
                col8.metric(label="UnitID_nunique", value=st.session_state.df_sales_info['UnitID'].nunique())
                col9.metric(label="Type_nunique", value=st.session_state.df_sales_info['Type'].nunique())
                col10.metric(label="Currency_nunique", value = st.session_state.df_sales_info['Currency'].nunique())

                col11,col12,col13,col14,col15,col16 = st.columns(6)
                col11.metric(label="Quantity_0_Sales", value = (st.session_state.df_sales_info[st.session_state.df_sales_info['Quantity']==0]['Quantity'].count()))
                col12.metric(label="Quantity_-ve_Sales", value = (st.session_state.df_sales_info[st.session_state.df_sales_info['Quantity']<0]['Quantity'].count()))
                # Calculating total number of unique ProductID-LocationID combinations in sales file
                if 'ProductID' in st.session_state.df_sales_subselect.columns and 'LocationID' in st.session_state.df_sales_subselect.columns:
                    unique_combinations = st.session_state.df_sales_subselect.groupby(['ProductID', 'LocationID']).size().reset_index(name='Count')
                    total_combinations = unique_combinations.shape[0]
                    st.write('Total number of ProductID-LocationID combinations in sales file:', total_combinations)
                else:
                    st.info('ProductID or LocationID column missing in subselected sales data.')

                # Calculating Total ProductID, LocationID combinations for which sales is not done
                PL_combo_without_sales = unique_PL_combinations - total_combinations
                st.write('Total ProductID, LocationID combinations for which sales is not done:', PL_combo_without_sales)

            # Exceptions of Input DataFrame
            # -----------------------------
            st.subheader('Exceptions')
            # Null Checks for Input Data Frame
            # --------------------------------
            with st.expander("Null Checks"): 
                ip_DataFrame_for_null_check = st.session_state.df_sales_subselect
                op_DataFrame_for_null_check = pd.DataFrame()
                op_DataFrame_for_null_check = check_null_Agg(ip_DataFrame_for_null_check,op_DataFrame_for_null_check)
                op_DataFrame_for_null_check_summary=op_DataFrame_for_null_check[op_DataFrame_for_null_check['Null_agg']>0]
                
                if (op_DataFrame_for_null_check_summary.empty == True):
                    st.success('No Nulls found in the DataFrame', icon="✅")
                else:
                    st.write(op_DataFrame_for_null_check_summary)
            
            # Duplicate Checks for Input Data Frame
            # --------------------------------
            with st.expander("Duplicate Checks"):
                ip_DataFrame_for_dup_check = st.session_state.df_sales_subselect
                if ip_DataFrame_for_dup_check.empty == False :
                    op_DataFrame_for_dup_check = pd.DataFrame()
                    KeyField = ['ProductID','LocationID','ValidDay','Type']
                    op_DataFrame_for_dup_check = row_find_duplicates(ip_DataFrame_for_dup_check,op_DataFrame_for_dup_check,KeyField)
                    op_DataFrame_for_dup_check_summary = op_DataFrame_for_dup_check[(op_DataFrame_for_dup_check['KeyField_is_Dup']>0) | (op_DataFrame_for_dup_check['Row_is_Dup']>0)]
                    
                    if (op_DataFrame_for_dup_check_summary.empty == True):
                        st.success('No Duplicates found in the DataFrame', icon="✅")
                    else:
                        st.write(op_DataFrame_for_dup_check_summary)
                        st.write('Duplicate Exception Records:',op_DataFrame_for_dup_check_summary.shape[0])#,'Duplicate Exception Columns :',op_DataFrame_for_dup_check_summary.shape[1]-st.session_state.df_sales_info.shape[1])
            
            # ValidDay Checks for Input Data Frame
            # ------------------------------------
            with st.expander("Valid Day Time Series Check"):
                st.write('Missing Dates for Sales - ValidDay')
                missing_dates = pd.date_range(start=st.session_state.df_sales_subselect['ValidDay'].min(), end=st.session_state.df_sales_subselect['ValidDay'].max()).difference(st.session_state.df_sales_subselect['ValidDay'])
                df_sale_missing_dates = pd.DataFrame(missing_dates, columns = ['Missing_Dates'])
                df_sale_missing_dates['Missing_Dates'] = pd.to_datetime(df_sale_missing_dates['Missing_Dates'])
                df_sale_missing_dates['Missing_Dates'] = df_sale_missing_dates['Missing_Dates'].dt.strftime('%Y/%m/%d')
                st.write(ip_DataFrame_for_dup_check.empty)
                st.write(df_sale_missing_dates)

            # Quantity Checks for Input Data Frame
            # ------------------------------------
            with st.expander("Quantity Check"):
                missing_dates = pd.date_range(start=st.session_state.df_sales_subselect['ValidDay'].min(), end=st.session_state.df_sales_subselect['ValidDay'].max()).difference(st.session_state.df_sales_subselect['ValidDay'])
                df_sale_Quantity_is_0 = st.session_state.df_sales_info[st.session_state.df_sales_info['Quantity']== 0]
                df_sale_Quantity_is_negative = st.session_state.df_sales_info[st.session_state.df_sales_info['Quantity']< 0]
                
                if df_sale_Quantity_is_0.empty == True:
                    st.success('No 0 Sales!', icon="✅")
                else:
                    st.write('Quantity with 0 Sales:', df_sale_Quantity_is_0)
                
                if df_sale_Quantity_is_negative.empty == True:
                    st.success('No Negative Sales!', icon="✅")
                else:
                    st.write('Quantity with Negative Sales:',df_sale_Quantity_is_negative)

            # Set Relations between Input Data Frames
            # ------------------------------------
            # Set Relations between Sales and Products
            with st.expander("Sales[ProductID] vs Product File"):
                prod_set_diff_df = pd.DataFrame()
                df1_set_check_name = 'Products'
                df1_set_check = st.session_state.df_prod_subselect

                df2_set_check_name = 'Sales'
                df2_set_check = st.session_state.df_sales_subselect
                
                Column_name = "ProductID"
                Df_Differences = pd.DataFrame()
                prod_set_diff_df = set_diff(df1_set_check_name,df1_set_check,
                                df2_set_check_name,df2_set_check,
                                Column_name,
                                Df_Differences)
                st.write(prod_set_diff_df)

            # Set Relations between Sales and Locations
            with st.expander("Sales[LocationID] vs Location File"):
                loc_set_diff_df = pd.DataFrame()
                df1_set_check_name = 'Locations'
                df1_set_check = st.session_state.df_loc_subselect

                df2_set_check_name = 'Sales'
                df2_set_check = st.session_state.df_sales_subselect

                Column_name = "LocationID"
                Df_Differences= pd.DataFrame()
                loc_set_diff_df = set_diff(df1_set_check_name,df1_set_check,
                                df2_set_check_name,df2_set_check,
                                Column_name,
                                Df_Differences)
                st.write(loc_set_diff_df)

            # Visualizations for Input Data Frame
            # ----------------------------------
            with st.expander("Visualizations"):
            # Null Checks for Input Data Frame
            # --------------------------------
                if 'ProductID_null' in op_DataFrame_for_null_check_summary.columns:
                    prod_null_var =  op_DataFrame_for_null_check_summary['ProductID_null'].sum()
                else : 
                    prod_null_var = 0
                
                if 'LocationID_null' in op_DataFrame_for_null_check_summary.columns:
                    loc_null_var =  op_DataFrame_for_null_check_summary['LocationID_null'].sum()
                else : 
                    loc_null_var = 0
                df_null_visual_rows = [
                                ['Unique_Products',st.session_state.df_sales_info['ProductID'].nunique()],
                                ['Unique_Locations',st.session_state.df_sales_info['LocationID'].nunique()],
                                ['Total_Nulls',op_DataFrame_for_null_check_summary.shape[0]],
                                ['Nulls_in_ProductID',prod_null_var],
                                ['Nulls_in_LocationID',loc_null_var],
                                ['Nulls_in_Other_Fields',op_DataFrame_for_null_check_summary[op_DataFrame_for_null_check_summary['Null_agg']>1]['Null_agg'].count()]
                                ]
                df_null_visual = pd.DataFrame(df_null_visual_rows,columns = ['Category','count'])
                df_null_visual_fig = px.bar(df_null_visual, x="Category", y="count", color='Category',hover_data=["Category", "count"],height=400,title='Null Checks')
                st.write(df_null_visual_fig)

            # Time Series Graph with Slider Option
                df_time_series = st.session_state.df_sales_subselect.groupby(['ValidDay'],as_index = False).agg(Quantity = pd.NamedAgg(column = 'Quantity',aggfunc = 'sum')).sort_values(by = 'ValidDay')

                df_time_series_plot = px.line(df_time_series,x= 'ValidDay',y='Quantity')
                df_time_series_plot.update_traces(line_color='peru', line_width=2)
                
                df_time_series_plot.update_layout(title_text="Time series ValidDay vs Sales Quantity",height = 700, width = 1400)
                
                df_time_series_plot.update_layout(
                    xaxis=dict(
                        rangeselector=dict(
                            buttons=list([
                                dict(count=1,
                                    label="1m",
                                    step="month",
                                    stepmode="backward"),
                                dict(count=6,
                                    label="6m",
                                    step="month",
                                    stepmode="backward"),
                                dict(count=1,
                                    label="YTD",
                                    step="year",
                                    stepmode="todate"),
                                dict(count=1,
                                    label="1y",
                                    step="year",
                                    stepmode="backward"),
                                dict(step="all")
                            ])
                        ),
                        rangeslider=dict(
                            visible=True
                        ),
                    )
                )                
                df_time_series_plot.update_layout(template = 'plotly_white')
                st.write(df_time_series_plot)

            # Exceptions of Input DataFrame
            # -----------------------------
            st.subheader('Extract Exceptions')
            with st.expander("Download Exceptions"):
                sale_exceptions = st.session_state.df_sales_subselect.merge(op_DataFrame_for_null_check,on=st.session_state.sales_selected_cols).merge(op_DataFrame_for_dup_check,on=st.session_state.sales_selected_cols )
                sale_exceptions = sale_exceptions.drop_duplicates()
                op_extension = 'xlsx'
                output = BytesIO()
                writer = pd.ExcelWriter(output, engine='xlsxwriter')

                sale_data = [['ProductID_Total_Count',st.session_state.df_sales_info['ProductID'].count() ],
                            ['ProductID_unique_Count',st.session_state.df_sales_info['ProductID'].nunique() ], 
                            ['ProductName_Unique_Count', st.session_state.df_sales_info['Name'].nunique()], 
                            
                            ['LocationID_Unique_Count', st.session_state.df_sales_info['LocationID'].nunique()], 
                            ['LocationName_Unique_Count', st.session_state.df_sales_info['LocationName'].nunique()],
                            
                            ['ValidDay_min', st.session_state.df_sales_info['ValidDay'].min()],
                            ['ValidDay_max',st.session_state.df_sales_info['ValidDay'].max()],
                            ['ValidDay_nunique', st.session_state.df_sales_info['ValidDay'].nunique()],
                            
                            ['Type',st.session_state.df_sales_info['Type'].nunique()],
                            ['Currency',st.session_state.df_sales_info['Currency'].nunique() ],

                            ['Currency',st.session_state.df_sales_info['Currency'].nunique() ],

                            ['0-Sales',st.session_state.df_sales_info[st.session_state.df_sales_info['Quantity']== 0]['Quantity'].count() ],
                            ['Negative-Sales',st.session_state.df_sales_info[st.session_state.df_sales_info['Quantity']<0]['Quantity'].count()] ,
                            ['# Missing Dates in ValidDay Series ', df_sale_missing_dates.shape[0]],

                            ['# Nulls in DataFrame', op_DataFrame_for_null_check_summary.shape[0]],
                            ['# Duplicates in DataFrame', op_DataFrame_for_dup_check_summary.shape[0]],
                            ]
                sale_summary = pd.DataFrame(sale_data, columns=['Description', 'value'])
                sale_summary.to_excel(writer, index=False, sheet_name='Sales_Stats')
                if  (op_DataFrame_for_null_check_summary.empty == False):
                    op_DataFrame_for_null_check_summary.to_excel(writer, index=False, sheet_name='Nulls')
                
                if (op_DataFrame_for_dup_check_summary.empty == False):
                    op_DataFrame_for_dup_check_summary.to_excel(writer, index=False, sheet_name='Duplicates')
                
                if prod_set_diff_df.empty == False:
                    prod_set_diff_df.to_excel(writer, index=False, sheet_name='Products_Set_Differences')

                if loc_set_diff_df.empty == False:
                    loc_set_diff_df.to_excel(writer, index=False, sheet_name='Locations_Set_Differences')

                if df_sale_missing_dates.empty == False:
                    df_sale_missing_dates.to_excel(writer, index=False, sheet_name='Missing_ValidDays')

                if df_sale_Quantity_is_0.empty == False:
                    df_sale_Quantity_is_0.to_excel(writer, index=False, sheet_name='0_Sales')

                if df_sale_Quantity_is_negative.empty == False : 
                    df_sale_Quantity_is_negative.to_excel(writer, index=False, sheet_name='Negavive_Sales')
                writer.close()
                sale_exceptions_download = output.getvalue()
                st.download_button(
                            label="Download All Sales Exceptions",
                            data = sale_exceptions_download,
                            file_name= 'Sales_Exceptions.xlsx',
                        )

# ============================================================================================================================================                                    
# Stocks Tab
# ----------
with Stocks:
    st.info('Pre Requisites : Products , Locations')
    if stocks_file is None :  
        st.error('Stocks File is not uploaded')
    else:
        if stocks_file.type == 'text/csv' :
            Stocks_init_upload = pd.read_csv(stocks_file,encoding = 'latin-1', delimiter=selected_symbol)
        elif stocks_file.type == 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' :
            Stocks_init_upload = pd.read_excel(stocks_file)
        elif stocks_file.type == 'application/octet-stream':
            Stocks_init_upload = pd.read_parquet(stocks_file,engine = "pyarrow")
        else :
            st.write('Uploaded File not in accepted Format')

        st.subheader('Uploaded File')
        st.write(Stocks_init_upload.head())
        st.write('Columns of Location File Uploaded \n',tuple(Stocks_init_upload.columns))
    
        def stocks_rename_callback():
            st.session_state.df_stocks = Stocks_init_upload
            st.session_state.stocks_rename_button = True
            st.session_state.stocks_subselect_button = True

        def stocks_subselect_callback():
            st.session_state.df_stocks_subselect = st.session_state.df_stocks
            st.session_state.stocks_rename_button = True
            st.session_state.stocks_subselect_button = True
        
        default_df_stocks = pd.DataFrame({'ProductID':[],
                                    'Name':[],
                                    'LocationID':[],
                                    'LocationName':[],
                                    'ValidDay':[],       
                                    'Quantity':[],
                                    'UnitID':[],
                                    })
        
        st.write('Standardized Stocks DataFrame Columns : \n',tuple(default_df_stocks.columns))
        
        # Rename Input Data Frame's Fields to Default
        # -------------------------------------------
        with st.expander("Rename_Stocks"):
            with st.form(key="stocks_rename_form"):
                    
                st.session_state.stocks_cols = st.multiselect('select columns:', Stocks_init_upload.columns,default=[])
                st.session_state.stocks_new_cols = st.multiselect('select rename_cols', default_df_stocks.columns,default=[])
                stocks_rename_button = st.form_submit_button(label='Rename',on_click = stocks_rename_callback())
                
                if stocks_rename_button or st.session_state.stocks_rename_button:
                    for indx in range(len(st.session_state.stocks_cols)):
                        st.write(st.session_state.stocks_cols[indx]," - ",st.session_state.stocks_new_cols[indx])
                        st.session_state.df_stocks = st.session_state.df_stocks.rename(columns={st.session_state.stocks_cols[indx]: st.session_state.stocks_new_cols[indx]})           
            st.write(st.session_state.df_stocks.head())            
        
        # Subselect desired fields from input Data Frame
        # ----------------------------------------------
        st.session_state.df_stocks_subselect = st.session_state.df_stocks 
        with st.expander("Subselect_Stocks"):   
            with st.form(key="stocks_sub_select_form"):
                st.session_state.stocks_selected_cols = st.multiselect('select columns:', st.session_state.df_stocks_subselect.columns,default=[])
                stocks_subselect_button = st.form_submit_button(label='Subselect',on_click = stocks_subselect_callback())
                if stocks_subselect_button or st.session_state.stocks_subselect_button:
                    st.write(st.session_state.stocks_selected_cols)
                    st.session_state.df_stocks_subselect = st.session_state.df_stocks_subselect[st.session_state.stocks_selected_cols]

        # Type Casting the Input DataFrame
        # --------------------------------
        if (st.session_state.df_stocks_subselect.empty == False):    
            st.session_state.df_stocks_subselect = st.session_state.df_stocks_subselect.astype('string')
            
            if ('Quantity' in  st.session_state.df_stocks_subselect.columns) :
                st.session_state.df_stocks_subselect['Quantity'] = st.session_state.df_stocks_subselect['Quantity'].astype('Float64')
           
            if ('ValidDay' in  st.session_state.df_stocks_subselect.columns) :    
                st.session_state.df_stocks_subselect['ValidDay'] = pd.to_datetime(st.session_state.df_stocks_subselect['ValidDay'])
                st.session_state.df_stocks_subselect['ValidDay'] = st.session_state.df_stocks_subselect['ValidDay'].dt.strftime('%Y/%m/%d')
                st.info('Defaulted ValidDay date fields to YYYY/MM/DD Format')
            st.write(st.session_state.df_stocks_subselect.head())            
        
        # Statistics of Input Data Frame
        # ------------------------------
            st.session_state.df_stocks_info = st.session_state.df_stocks_subselect                        
            with st.expander("Stocks Stats"):
                st.session_state.df_stocks_info = pd.concat([st.session_state.df_stocks_info,default_df_stocks],axis = 0)
                st.write(st.session_state.df_stocks_info.head())

                col1,col2,col3,col4,col5,col6 = st.columns(6)
                col1.metric(label="Stocks_Dateframe_Shape", value=st.session_state.df_stocks_info.shape[0],delta = st.session_state.df_stocks_info.shape[1])
                col2.metric(label="ProductID_Total_Count", value=st.session_state.df_stocks_info['ProductID'].count())
                col3.metric(label="ProductID_Unique_Count", value=st.session_state.df_stocks_info['ProductID'].nunique())
                col4.metric(label="ProductName_Unique_Count", value=st.session_state.df_stocks_info['Name'].nunique())
                col5.metric(label="LocationID_Unique_Count", value=st.session_state.df_stocks_info['LocationID'].nunique())
                col6.metric(label="LocationName_Unique_Count", value=st.session_state.df_stocks_info['LocationName'].nunique())
                
                col5,col6,col7,col8,col9,col10 = st.columns(6)
                col5.metric(label="ValidDay_min", value=st.session_state.df_stocks_info['ValidDay'].min())
                col6.metric(label="ValidDay_max", value=st.session_state.df_stocks_info['ValidDay'].max())
                col7.metric(label="ValidDay_nunique", value=st.session_state.df_stocks_info['ValidDay'].nunique())
                col8.metric(label="UnitID_nunique", value=st.session_state.df_stocks_info['UnitID'].nunique())

                col11,col12,col13,col14,col15,col16 = st.columns(6)
                col11.metric(label="Quantity_0_Stocks", value = (st.session_state.df_stocks_info[st.session_state.df_stocks_info['Quantity']==0]['Quantity'].count()))
                col12.metric(label="Quantity_-ve_Stocks", value = (st.session_state.df_stocks_info[st.session_state.df_stocks_info['Quantity']<0]['Quantity'].count()))

                #Calculating Total number of ProductID-LocationID combinations in stocks file
                if 'ProductID' in st.session_state.df_stocks_subselect.columns and 'LocationID' in st.session_state.df_stocks_subselect.columns:
                    unique_combinations = st.session_state.df_stocks_subselect.groupby(
                        ['ProductID', 'LocationID']).size().reset_index(name='Count')
                    total_combinations = unique_combinations.shape[0]
                    st.write('Total number of ProductID-LocationID combinations in stocks file:', total_combinations)
                else:
                    st.info('ProductID or LocationID column missing in subselected stocks data.')

                # Calculating ProductID-LocationID combinations in Sales which are not in stocks
                if 'ProductID' in st.session_state.df_stocks_subselect.columns and 'LocationID' in st.session_state.df_stocks_subselect.columns and 'ProductID' in st.session_state.df_sales_subselect.columns and 'LocationID' in st.session_state.df_sales_subselect.columns:
                    # Create Combination columns in both DataFrames
                    st.session_state.df_sales_subselect["Combination"] = st.session_state.df_sales_subselect["ProductID"].astype(str) + "_" + st.session_state.df_sales_subselect['LocationID'].astype(str)
                    st.session_state.df_stocks_subselect["Combination"] = st.session_state.df_stocks_subselect["ProductID"].astype(str) + "_" + st.session_state.df_stocks_subselect['LocationID'].astype(str)

                    not_in_stocks_df = st.session_state.df_sales_subselect[~st.session_state.df_sales_subselect['Combination'].isin(st.session_state.df_stocks_subselect['Combination'])]
                    unique_combinations_count = not_in_stocks_df['Combination'].nunique()
                    st.write('ProductID-LocationID combinations in Sales which are not in stocks:', unique_combinations_count )
                else:
                    st.write('ProductID or LocationID column missing in subselected data.')

                # Calculating ProductID-LocationID combinations in Stocks file which are not in sales
                if ('ProductID' in st.session_state.df_stocks_subselect.columns and 'LocationID' in st.session_state.df_stocks_subselect.columns and 'ProductID' in st.session_state.df_sales_subselect.columns and 'LocationID' in st.session_state.df_sales_subselect.columns):

                    # Find unique combinations in Stocks but not in Sales
                    not_in_sales_df = st.session_state.df_stocks_subselect[~st.session_state.df_stocks_subselect['Combination'].isin(st.session_state.df_sales_subselect['Combination'])]
                    # Count unique combinations
                    unique_combinations_count = not_in_sales_df['Combination'].nunique()
                    st.write('ProductID-LocationID combinations in Stocks which are not in Sales:',unique_combinations_count)
                else:
                    st.write('ProductID or LocationID column missing in subselected data.')
            
            # Exceptions of Input DataFrame
            # -----------------------------
            st.subheader('Exceptions')
            # Null Checks for Input Data Frame
            # --------------------------------
            with st.expander("Null Checks"): 
                ip_DataFrame_for_null_check = st.session_state.df_stocks_subselect
                op_DataFrame_for_null_check = pd.DataFrame()
                op_DataFrame_for_null_check = check_null_Agg(ip_DataFrame_for_null_check,op_DataFrame_for_null_check)
                op_DataFrame_for_null_check_summary=op_DataFrame_for_null_check[op_DataFrame_for_null_check['Null_agg']>0]
                if (op_DataFrame_for_null_check_summary.empty == True):
                    #st.write('No Nulls found in the DataFrame')
                    st.success('No Nulls found in the DataFrame', icon="✅")
                else:
                    st.write(op_DataFrame_for_null_check_summary)

            # Duplicate Checks for Input Data Frame
            # -------------------------------------
            with st.expander("Duplicate Checks"):
                ip_DataFrame_for_dup_check = st.session_state.df_stocks_subselect
                if ip_DataFrame_for_dup_check.empty == False :
                    op_DataFrame_for_dup_check = pd.DataFrame()
                    KeyField = ['ProductID','LocationID','ValidDay']
                    op_DataFrame_for_dup_check = row_find_duplicates(ip_DataFrame_for_dup_check,op_DataFrame_for_dup_check,KeyField)
                    op_DataFrame_for_dup_check_summary = op_DataFrame_for_dup_check[(op_DataFrame_for_dup_check['KeyField_is_Dup']>0) | (op_DataFrame_for_dup_check['Row_is_Dup']>0)]
                    
                    if (op_DataFrame_for_dup_check_summary.empty == True):
                        #st.write('No Duplicates found in the DataFrame')
                        st.success('No Duplicates found in the DataFrame', icon="✅")
                    else:
                        st.write(op_DataFrame_for_dup_check_summary)
                        st.write('Duplicate Exception Records:',op_DataFrame_for_dup_check_summary.shape[0],'Duplicate Exception Columns :',op_DataFrame_for_dup_check_summary.shape[1]-st.session_state.df_stocks_info.shape[1])
            
            # ValidDay Checks for Input Data Frame
            # ------------------------------------
            with st.expander("Valid Day Time Series Check"):
                st.write('Missing Dates for Stocks - ValidDay')
                missing_dates = pd.date_range(start=st.session_state.df_stocks_subselect['ValidDay'].min(), end=st.session_state.df_stocks_subselect['ValidDay'].max()).difference(st.session_state.df_stocks_subselect['ValidDay'])
                df_stock_missing_dates = pd.DataFrame(missing_dates, columns = ['Missing_Dates'])
                df_stock_missing_dates['Missing_Dates'] = pd.to_datetime(df_stock_missing_dates['Missing_Dates'])
                df_stock_missing_dates['Missing_Dates'] = df_stock_missing_dates['Missing_Dates'].dt.strftime('%Y/%m/%d')
                st.write(df_stock_missing_dates)
            
            # Quantity Checks for Input Data Frame
            # ------------------------------------
            with st.expander("Quantity Check"):
                missing_dates = pd.date_range(start=st.session_state.df_stocks_subselect['ValidDay'].min(), end=st.session_state.df_stocks_subselect['ValidDay'].max()).difference(st.session_state.df_stocks_subselect['ValidDay'])
                df_stock_Quantity_is_0 = st.session_state.df_stocks_info[st.session_state.df_stocks_info['Quantity']== 0]
                df_stock_Quantity_is_negative = st.session_state.df_stocks_info[st.session_state.df_stocks_info['Quantity']< 0]
                
                if df_stock_Quantity_is_0.empty == True:
                    st.success('No 0 Stocks!', icon="✅")
                else:
                    st.write('Quantity with 0 Stocks:', df_stock_Quantity_is_0)
                
                if df_stock_Quantity_is_negative.empty == True:
                    st.success('No Negative Stocks!', icon="✅")
                else:
                    st.write('Quantity with Negative Stocks:',df_stock_Quantity_is_negative)

            # Set Relations between Input Data Frames
            # ------------------------------------
            # Set Relations between Stocks and Products
            with st.expander("Stocks[ProductID] vs Product File"):
                prod_set_diff_df = pd.DataFrame()
                df1_set_check_name = 'Products'
                df1_set_check = st.session_state.df_prod_subselect
                df2_set_check_name = 'Stocks'
                df2_set_check = st.session_state.df_stocks_subselect
                Column_name = "ProductID"
                Df_Differences = pd.DataFrame()
                prod_set_diff_df = set_diff(df1_set_check_name,df1_set_check,
                                df2_set_check_name,df2_set_check,
                                Column_name,
                                Df_Differences)
                st.write(prod_set_diff_df)

            # Set Relations between Stocks and Locations
            with st.expander("Stocks[LocationID] vs Location File"):
                loc_set_diff_df = pd.DataFrame()
                df1_set_check_name = 'Locations'
                df1_set_check = st.session_state.df_loc_subselect

                df2_set_check_name = 'Stocks'
                df2_set_check = st.session_state.df_stocks_subselect

                Column_name = "LocationID"

                Df_Differences= pd.DataFrame()
                loc_set_diff_df = set_diff(df1_set_check_name,df1_set_check,
                                df2_set_check_name,df2_set_check,
                                Column_name,
                                Df_Differences)
                st.write(loc_set_diff_df)

            # Visualizations for Input Data Frame
            # -----------------------------------
            with st.expander("Visualizations"):
            # Null Checks for Input Data Frame
                if 'ProductID_null' in op_DataFrame_for_null_check_summary.columns:
                    prod_null_var =  op_DataFrame_for_null_check_summary['ProductID_null'].sum()
                else : 
                    prod_null_var = 0
                
                if 'LocationID_null' in op_DataFrame_for_null_check_summary.columns:
                    loc_null_var =  op_DataFrame_for_null_check_summary['LocationID_null'].sum()
                else : 
                    loc_null_var = 0
            
                df_null_visual_rows = [
                                ['Unique_Products',st.session_state.df_stocks_info['ProductID'].nunique()],
                                ['Unique_Locations',st.session_state.df_stocks_info['LocationID'].nunique()],
                                ['Total_Nulls',op_DataFrame_for_null_check_summary.shape[0]],
                                ['Nulls_in_ProductID',prod_null_var],
                                ['Nulls_in_LocationID',loc_null_var],
                                ['Nulls_in_Other_Fields',op_DataFrame_for_null_check_summary[op_DataFrame_for_null_check_summary['Null_agg']>1]['Null_agg'].count()]
                                ]
                df_null_visual = pd.DataFrame(df_null_visual_rows,columns = ['Category','count'])
                df_null_visual_fig = px.bar(df_null_visual, x="Category", y="count", color='Category',hover_data=["Category", "count"],height=400,title='Null Checks')
                st.write(df_null_visual_fig)

            # Time Series Graph with Slider Option
                df_time_series = st.session_state.df_stocks_subselect.groupby(['ValidDay'],as_index = False).agg(Quantity = pd.NamedAgg(column = 'Quantity',aggfunc = 'sum')).sort_values(by = 'ValidDay')
                df_time_series_plot = px.line(df_time_series,x= 'ValidDay',y='Quantity')
                df_time_series_plot.update_traces(line_color='peru', line_width=2)                
                df_time_series_plot.update_layout(title_text="Time series ValidDay vs Stock Quantity",height = 700, width = 1400,)
                df_time_series_plot.update_layout(
                    xaxis=dict(
                        rangeselector=dict(
                            buttons=list([
                                dict(count=1,
                                    label="1m",
                                    step="month",
                                    stepmode="backward"),
                                dict(count=6,
                                    label="6m",
                                    step="month",
                                    stepmode="backward"),
                                dict(count=1,
                                    label="YTD",
                                    step="year",
                                    stepmode="todate"),
                                dict(count=1,
                                    label="1y",
                                    step="year",
                                    stepmode="backward"),
                                dict(step="all")
                            ])
                        ),
                        rangeslider=dict(
                            visible=True
                        ),
                    )
                )    
                df_time_series_plot.update_layout(template = 'plotly_white')            
                st.write(df_time_series_plot)

            # Exceptions of Input DataFrame
            # ------------------------------
            st.subheader('Extract Exceptions')
            with st.expander("Download Exceptions"):
                stock_exceptions = st.session_state.df_stocks_subselect.merge(op_DataFrame_for_null_check,on=st.session_state.stocks_selected_cols).merge(op_DataFrame_for_dup_check,on=st.session_state.stocks_selected_cols )
                stock_exceptions = stock_exceptions.drop_duplicates()
                op_extension = 'xlsx'
                output = BytesIO()
                writer = pd.ExcelWriter(output, engine='xlsxwriter')
                stock_data = [['ProductID_Total_Count',st.session_state.df_stocks_info['ProductID'].count() ],
                            ['ProductID_unique_Count',st.session_state.df_stocks_info['ProductID'].nunique() ], 
                            ['ProductName_Unique_Count', st.session_state.df_stocks_info['Name'].nunique()], 
                            
                            ['LocationID_Unique_Count', st.session_state.df_stocks_info['LocationID'].nunique()], 
                            ['LocationName_Unique_Count', st.session_state.df_stocks_info['LocationName'].nunique()],
                            
                            ['ValidDay_min', st.session_state.df_stocks_info['ValidDay'].min()],
                            ['ValidDay_max',st.session_state.df_stocks_info['ValidDay'].max()],
                            ['ValidDay_nunique', st.session_state.df_stocks_info['ValidDay'].nunique()],

                            ['0-Stocks',st.session_state.df_stocks_info[st.session_state.df_stocks_info['Quantity']== 0]['Quantity'].count() ],
                            ['Negative-Stocks',st.session_state.df_stocks_info[st.session_state.df_stocks_info['Quantity']<0]['Quantity'].count()] ,
                            ['# Missing Dates in ValidDay Series ', df_stock_missing_dates.shape[0]],

                            ['# Nulls in DataFrame', op_DataFrame_for_null_check_summary.shape[0]],
                            ['# Duplicates in DataFrame', op_DataFrame_for_dup_check_summary.shape[0]],
                            ]
                stock_summary = pd.DataFrame(stock_data, columns=['Description', 'value'])
                stock_summary.to_excel(writer, index=False, sheet_name='Stocks_Stats')

                if  (op_DataFrame_for_null_check_summary.empty == False):
                    op_DataFrame_for_null_check_summary.to_excel(writer, index=False, sheet_name='Nulls')
                
                if (op_DataFrame_for_dup_check_summary.empty == False):
                    op_DataFrame_for_dup_check_summary.to_excel(writer, index=False, sheet_name='Duplicates')
                
                if prod_set_diff_df.empty == False:
                    prod_set_diff_df.to_excel(writer, index=False, sheet_name='Products_Set_Differences')

                if loc_set_diff_df.empty == False:
                    loc_set_diff_df.to_excel(writer, index=False, sheet_name='Locations_Set_Differences')

                if df_stock_missing_dates.empty == False:
                    df_stock_missing_dates.to_excel(writer, index=False, sheet_name='Missing_ValidDays')

                if df_stock_Quantity_is_0.empty == False:
                    df_stock_Quantity_is_0.to_excel(writer, index=False, sheet_name='0_Stocks')

                if df_stock_Quantity_is_negative.empty == False : 
                    df_stock_Quantity_is_negative.to_excel(writer, index=False, sheet_name='Negavive_Stocks')
                writer.close()
                stock_exceptions_download = output.getvalue()
                st.download_button(
                            label="Download All Stocks Exceptions",
                            data = stock_exceptions_download,
                            file_name= 'Stocks_Exceptions.xlsx',
                        )

# ============================================================================================================================================                                    
# Promotions Tab
# --------------
with Promotions:
    #st.write(':red[Pre Requisites : Products , Locations]')
    st.info('Pre Requisites : Products , Locations')
    if promotions_file is None :
        st.error('Promotions File is not uploaded')
    else:
        if promotions_file.type == 'text/csv' :
            Promotions_init_upload = pd.read_csv(promotions_file,encoding = 'latin-1', delimiter=selected_symbol)
        elif promotions_file.type == 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' :
            Promotions_init_upload = pd.read_excel(promotions_file)
        elif promotions_file.type == 'application/octet-stream':
            Promotions_init_upload = pd.read_parquet(promotions_file,engine = "pyarrow")
        else:
            st.write('Uploaded File not in accepted Format')
        
            st.subheader('Uploaded File')
        st.write(Promotions_init_upload.head())
        st.write('Columns of Promotions File Uploaded \n',tuple(Promotions_init_upload.columns))
    
        def promotions_rename_callback():
            st.session_state.df_promotions = Promotions_init_upload
            st.session_state.promotions_rename_button = True
            st.session_state.promotions_subselect_button = True

        def promotions_subselect_callback():
            st.session_state.df_promotions_subselect = st.session_state.df_promotions
            st.session_state.promotions_rename_button = True
            st.session_state.promotions_subselect_button = True
        
        default_df_promotions = pd.DataFrame({'PromotionID':[],
                                              'Description':[],
                                              'ProductID':[],
                                              'ProductName':[],
                                              'LocationID':[],
                                              'LocationName':[],
                                              'Strategy':[],
                                              'Value':[],
                                              'BuyQuantity':[],
                                              'Spend':[],
                                              'Condition':[],
                                              'BuyLimit':[],
                                              'ActiveFrom':[],       
                                              'ActiveUpTo':[],
                                    })
        
        st.write('Standardized Promotions DataFrame Columns : \n',tuple(default_df_promotions.columns))
        
        # Rename Input Data Frame's Fields to Default
        # -------------------------------------------
        with st.expander("Rename_Promotions"):
            with st.form(key="promotions_rename_form"):
                    
                st.session_state.promotions_cols = st.multiselect('select columns:', Promotions_init_upload.columns,default=[])
                st.session_state.promotions_new_cols = st.multiselect('select rename_cols', default_df_promotions.columns,default=[])
                promotions_rename_button = st.form_submit_button(label='Rename',on_click = promotions_rename_callback())
                
                
                if promotions_rename_button or st.session_state.promotions_rename_button:
                    for indx in range(len(st.session_state.promotions_cols)):
                        st.write(st.session_state.promotions_cols[indx]," - ",st.session_state.promotions_new_cols[indx])
                        st.session_state.df_promotions = st.session_state.df_promotions.rename(columns={st.session_state.promotions_cols[indx]: st.session_state.promotions_new_cols[indx]})
                        
            st.write(st.session_state.df_promotions.head())

        # Subselect desired fields from input Data Frame
        # ----------------------------------------------            
        st.session_state.df_promotions_subselect = st.session_state.df_promotions
        with st.expander("Subselect_Promotions"):   
            with st.form(key="promotions_sub_select_form"):
                
                st.session_state.promotions_selected_cols = st.multiselect('select columns:', st.session_state.df_promotions_subselect.columns,default=[])
                
                promotions_subselect_button = st.form_submit_button(label='Subselect',on_click = promotions_subselect_callback())
                
                if promotions_subselect_button or st.session_state.promotions_subselect_button:
                    st.write(st.session_state.promotions_selected_cols)
                    st.session_state.df_promotions_subselect = st.session_state.df_promotions_subselect[st.session_state.promotions_selected_cols]

        # Type Casting the Input DataFrame
        # --------------------------------
        if (st.session_state.df_promotions_subselect.empty == False):    
            st.session_state.df_promotions_subselect = st.session_state.df_promotions_subselect.astype('string')

           # st.session_state.df_promotions_subselect['Value'] = np.where(st.session_state.df_promotions_subselect['Value'] == ' ',np.NaN,st.session_state.df_promotions_subselect['Value'])
            st.session_state.df_promotions_subselect['Value'] = st.session_state.df_promotions_subselect['Value'].astype(float)

           # st.session_state.df_promotions_subselect['BuyQuantity'] = np.where(st.session_state.df_promotions_subselect['BuyQuantity'] == ' ',np.NaN,st.session_state.df_promotions_subselect['BuyQuantity'])
            st.session_state.df_promotions_subselect['BuyQuantity'] = st.session_state.df_promotions_subselect['BuyQuantity'].astype(float)
            
            #st.session_state.df_promotions_subselect['Spend'] = np.where(st.session_state.df_promotions_subselect['Spend'] == ' ',np.NaN,st.session_state.df_promotions_subselect['Spend'])
            st.session_state.df_promotions_subselect['Spend'] = st.session_state.df_promotions_subselect['Spend'].astype(float)
            
            #st.session_state.df_promotions_subselect['BuyLimit'] = np.where(st.session_state.df_promotions_subselect['BuyLimit'] == ' ',np.NaN,st.session_state.df_promotions_subselect['BuyLimit'])
            st.session_state.df_promotions_subselect['BuyLimit'] = st.session_state.df_promotions_subselect['BuyLimit'].astype(float)

           
            if ('ActiveFrom' in  st.session_state.df_promotions_subselect.columns) :    
                st.session_state.df_promotions_subselect['ActiveFrom'] = pd.to_datetime(st.session_state.df_promotions_subselect['ActiveFrom'])
                st.session_state.df_promotions_subselect['ActiveFrom'] = st.session_state.df_promotions_subselect['ActiveFrom'].dt.strftime('%Y/%m/%d')
            
            if ('ActiveUpTo' in  st.session_state.df_promotions_subselect.columns) :    
                st.session_state.df_promotions_subselect['ActiveUpTo'] = pd.to_datetime(st.session_state.df_promotions_subselect['ActiveUpTo'])
                st.session_state.df_promotions_subselect['ActiveUpTo'] = st.session_state.df_promotions_subselect['ActiveUpTo'].dt.strftime('%Y/%m/%d')

                st.info('Defaulted Active From and Active Upto date field to YYYY/MM/DD Format')
            st.write(st.session_state.df_promotions_subselect.head())            

            # Statistics of Input Data Frame
            # ------------------------------
            st.session_state.df_promotions_info = st.session_state.df_promotions_subselect                        
            with st.expander("Promotions Stats"):
                st.session_state.df_promotions_info = pd.concat([st.session_state.df_promotions_info,default_df_promotions],axis = 0)
                st.write(st.session_state.df_promotions_info.head())
                
                col1,col2,col3,col4,col5 = st.columns(5)
                col1.metric(label="Promotions_Dateframe_Shape", value=st.session_state.df_promotions_info.shape[0],delta = st.session_state.df_promotions_info.shape[1])
                col2.metric(label="PromotionID_Total_Count", value=st.session_state.df_promotions_info['PromotionID'].count())
                col3.metric(label="PromotionID_Unique_Count", value=st.session_state.df_promotions_info['PromotionID'].nunique())
                col4.metric(label="Description_Total_Count", value=st.session_state.df_promotions_info['PromotionID'].count())
                col5.metric(label="Description_Unique_Count", value=st.session_state.df_promotions_info['PromotionID'].nunique())

                col6,col7,col8,col9,col10 = st.columns(5)
                col6.metric(label="ProductID_Total_Count", value=st.session_state.df_promotions_info['ProductID'].count())
                col7.metric(label="ProductID_Unique_Count", value=st.session_state.df_promotions_info['ProductID'].nunique())
                col8.metric(label="ProductName_Unique_Count", value=st.session_state.df_promotions_info['ProductName'].nunique())
                col9.metric(label="LocationID_Unique_Count", value=st.session_state.df_promotions_info['LocationID'].nunique())
                col10.metric(label="LocationName_Unique_Count", value=st.session_state.df_promotions_info['LocationName'].nunique())
                
                col11,col12,col13,col14,col15,col16 = st.columns(6)
                col11.metric(label="Strategy", value=st.session_state.df_promotions_info['Strategy'].nunique())
                col12.metric(label="Value", value=st.session_state.df_promotions_info['Value'].nunique())
                col13.metric(label="BuyQuantity", value=st.session_state.df_promotions_info['BuyQuantity'].nunique())
                col14.metric(label="Spend", value=st.session_state.df_promotions_info['Spend'].nunique())
                col15.metric(label="Condition", value=st.session_state.df_promotions_info['Condition'].nunique())
                col16.metric(label="BuyLimit", value=st.session_state.df_promotions_info['BuyLimit'].nunique())
                
                col17,col18,col19,col20 = st.columns(4)
                col17.metric(label="ActiveFrom_min", value=st.session_state.df_promotions_info['ActiveFrom'].min())
                col18.metric(label="ActiveFrom_max", value=st.session_state.df_promotions_info['ActiveFrom'].max())
                col19.metric(label="ActiveUpTo_min", value=st.session_state.df_promotions_info['ActiveUpTo'].min())
                col20.metric(label="ActiveUpTo_max", value=st.session_state.df_promotions_info['ActiveUpTo'].max())

            with st.expander("Additional Promotions Stats"):
                
                st.write('Available Promotion Types specified in Hierarchy : LEAFLET , CATALOG, SECONDARYDISPLAY, COUPON, TVAD, RADIOAD, ONLINEAD, PRICEREDUCTION, OTHER' )
                st.write('Strategy')
                #st.write('Unique non Blank Strategy count : ',(st.session_state.df_promotions_info['Strategy'] !='').nunique())
                st.write('Unique Strategy count : ', st.session_state.df_promotions_info['Strategy'].nunique())
                st.write('Strategies Uploaded : ',tuple((st.session_state.df_promotions_info['Strategy']).unique()))
                st.write('Available strategies are FIXEDPRICE, ABSOLUTE, RELATIVE, and FREEQUANTITY')
                
                
                #st.write('Value')
                st.write('If strategy is set --> Value must be specified')
                st.write('Total # Valid Values for which Strategy is set :',
                         # valid Strategy
                         # st.session_state.df_promotions_info[st.session_state.df_promotions_info['Strategy'].isin(['FIXEDPRICE', 'ABSOLUTE', 'RELATIVE','FREEQUANTITY'])]['Value'].count()
                         # Non Blank Strategy
                         st.session_state.df_promotions_info[st.session_state.df_promotions_info['Strategy'] != " "][
                             'Value'].count()
                         )

                total_strategies_missing_values = st.session_state.df_promotions_info[
                ~st.session_state.df_promotions_info['Strategy'].isna() &
                 st.session_state.df_promotions_info['Value'].isna()]['Strategy'].count()
                st.write('Total # Strategy for which Value is not set:', total_strategies_missing_values)


                st.write('If Value is set --> Strategy must be specified')
                # st.write('Total # Valid Strategies for which value is set :',
                #     # valid Strategy
                #     # st.session_state.df_promotions_info[st.session_state.df_promotions_info['Strategy'].isin(['FIXEDPRICE', 'ABSOLUTE', 'RELATIVE','FREEQUANTITY'])]['Value'].count()
                #     # Non Blank Values
                #     st.session_state.df_promotions_info[~st.session_state.df_promotions_info['Value'].isna()]['Strategy'].count()
                # )

                total_values_missing_strategy = st.session_state.df_promotions_info[
                    ~st.session_state.df_promotions_info['Value'].isna() &
                    st.session_state.df_promotions_info['Strategy'].isna()]['Value'].count()
                st.write('Total # Value for which Strategy is not set:', total_values_missing_strategy)

                total_buyquantity_missing_strategy = st.session_state.df_promotions_info[
                    ~st.session_state.df_promotions_info['BuyQuantity'].isna() &
                    st.session_state.df_promotions_info['Strategy'].isna()]['BuyQuantity'].count()
                st.write('Total # BuyQuantity for which Strategy is not set:', total_buyquantity_missing_strategy)

                total_spend_missing_strategy = st.session_state.df_promotions_info[
                    ~st.session_state.df_promotions_info['Spend'].isna() &
                    st.session_state.df_promotions_info['Strategy'].isna()]['Spend'].count()
                st.write('Total # Spend for which Strategy is not set:', total_spend_missing_strategy)


                total_condition_missing_strategy = st.session_state.df_promotions_info[
                    ~st.session_state.df_promotions_info['Condition'].isna() &
                    st.session_state.df_promotions_info['Strategy'].isna()]['Condition'].count()
                st.write('Total # Condition for which Strategy is not set:', total_condition_missing_strategy)


                total_buylimit_missing_strategy = st.session_state.df_promotions_info[
                    ~st.session_state.df_promotions_info['BuyLimit'].isna() &
                    st.session_state.df_promotions_info['Strategy'].isna()]['BuyLimit'].count()
                st.write('Total # BuyLimit for which Strategy is not set:', total_buylimit_missing_strategy)


                st.write('If Strategy = Relative then Value to be < 100')
                st.write('Total # Records with  Strategy = Relative and Value > 100 :',
                    # valid Strategy      
                    # st.session_state.df_promotions_info[st.session_state.df_promotions_info['Strategy'].isin(['FIXEDPRICE', 'ABSOLUTE', 'RELATIVE','FREEQUANTITY'])]['Value'].count()
                    # Non Blank Values
                    st.session_state.df_promotions_info[(st.session_state.df_promotions_info['Strategy'] == 'RELATIVE')&(st.session_state.df_promotions_info['Value']>100)]['Value'].count()
                )

                st.write('Total # valid (+ve) Values  :',
                    st.session_state.df_promotions_info[st.session_state.df_promotions_info['Value'] > 0]['Value'].count()
                )
    
                
                st.write('BuyQuantity and Spend')
                st.write('For all Records with Valid Strategy and Values : ')
                st.write('Record # with Valid Buy Quantity is +ve : ', 
                         st.session_state.df_promotions_info[st.session_state.df_promotions_info['BuyQuantity'] > 0]['BuyQuantity'].count()
                         )
                st.write('Record # with Valid BuyQuantity -> Spend is Empty : ', 
                         st.session_state.df_promotions_info[(st.session_state.df_promotions_info['Strategy'] != " ") &
                                                             (~st.session_state.df_promotions_info['Value'].isna()) &
                                                             (st.session_state.df_promotions_info['Spend'].isna())
                                                             ]
                                                             ['BuyQuantity'].count()
                         )
                
                st.write('Record # with Valid Spend is +ve : ',
                         st.session_state.df_promotions_info[st.session_state.df_promotions_info['Spend'] > 0]['Spend'].count()
                         )

                st.write('Record # with Valid Spend -> BuyQuantity is Empty : ',
                         st.session_state.df_promotions_info[(st.session_state.df_promotions_info['Strategy'] != " ") &
                                                             (~st.session_state.df_promotions_info['Value'].isna()) &
                                                             (st.session_state.df_promotions_info['BuyQuantity'].isna())
                                                             ]
                                                             ['Spend'].count()
                         )

                
                
                st.write('Condition')

                st.write('Condition Uploaded : ',tuple((st.session_state.df_promotions_info['Condition']).unique()))
                st.write('Available Conditions are LOYALTYCARD, COUPON, and FREEQULOYALTYCARDANDCOUPONANTITY')
                
                st.write('Record # with Valid Condition : ',
                         st.session_state.df_promotions_info[(st.session_state.df_promotions_info['Strategy'] != " ") &
                                                             (~st.session_state.df_promotions_info['Value'].isna())
                                                             ]
                                                             ['Condition'].count()
                         )
            

                st.write('Buy Limit')

                
                
                st.write('Record # with Valid Buy Limit is +ve : ', 
                         st.session_state.df_promotions_info[st.session_state.df_promotions_info['BuyLimit'] > 0]['BuyLimit'].count()
                         )

                st.write('1. BuyLimit >= BuyQuantity. \n  2. Strategy and Value must be specified \n 3. Spend is expected to be empty')

                st.write('Record # with Valid Buy Limit : ',
                         st.session_state.df_promotions_info[(st.session_state.df_promotions_info['Strategy'] != " ") &
                                                             (~st.session_state.df_promotions_info['Value'].isna())&
                                                             (st.session_state.df_promotions_info['Spend'].isna())&
                                                             (st.session_state.df_promotions_info['BuyLimit'] >= st.session_state.df_promotions_info['BuyQuantity'])
                                                             ]
                                                             ['BuyLimit'].count()
                         )

                # Calculating Total number of ProductID-LocationID combinations in Promotions file
                if 'ProductID' in st.session_state.df_promotions_subselect.columns and 'LocationID' in st.session_state.df_promotions_subselect.columns:
                    unique_combinations = st.session_state.df_promotions_subselect.groupby(
                        ['ProductID', 'LocationID']).size().reset_index(name='Count')
                    total_combinations = unique_combinations.shape[0]
                    st.write('Total number of ProductID-LocationID combinations in Promotions file:', total_combinations)
                else:
                    st.info('ProductID or LocationID column missing in subselected Promotions data.')

                # Calculating ProductID-LocationID combinations in Sales which are not in Promotions
                if 'ProductID' in st.session_state.df_sales_subselect.columns and 'LocationID' in st.session_state.df_sales_subselect.columns and 'ProductID' in st.session_state.df_promotions_subselect.columns and 'LocationID' in st.session_state.df_promotions_subselect.columns:
                    # Creating Combination columns in both DataFrames
                    st.session_state.df_promotions_subselect["Combination"] = st.session_state.df_promotions_subselect["ProductID"].astype(str) + "_" + st.session_state.df_promotions_subselect['LocationID'].astype(str)
                    st.session_state.df_sales_subselect["Combination"] = st.session_state.df_sales_subselect["ProductID"].astype(str) + "_" + st.session_state.df_sales_subselect['LocationID'].astype(str)

                    not_in_promotions_df = st.session_state.df_sales_subselect[~st.session_state.df_sales_subselect['Combination'].isin(st.session_state.df_promotions_subselect['Combination'])]
                    unique_combinations_count = not_in_promotions_df['Combination'].nunique()
                    st.write('ProductID-LocationID combinations in Sales which are not in Promotions:', unique_combinations_count )
                else:
                    st.write('ProductID or LocationID column missing in subselected data.')

                # Calculating ProductID-LocationID combinations in Promotions which are not in Sales
                if ('ProductID' in st.session_state.df_promotions_subselect.columns and 'LocationID' in st.session_state.df_promotions_subselect.columns and 'ProductID' in st.session_state.df_sales_subselect.columns and 'LocationID' in st.session_state.df_sales_subselect.columns):

                    # Finding unique combinations in Promotions but not in Sales
                    not_in_sales_df = st.session_state.df_promotions_subselect[~st.session_state.df_promotions_subselect['Combination'].isin(st.session_state.df_sales_subselect['Combination'])]
                    # Counting unique combinations
                    unique_combinations_count = not_in_sales_df['Combination'].nunique()
                    st.write('ProductID-LocationID combinations in Promotions which are not in Sales:', unique_combinations_count)
                else:
                    st.write('ProductID or LocationID column missing in subselected data.')
                
            # Exceptions of Input DataFrame
            # -----------------------------
            st.subheader('Exceptions')
            # Null Checks for Input Data Frame
            # --------------------------------
            with st.expander("Null Checks"): 
                ip_DataFrame_for_null_check = st.session_state.df_promotions_subselect
                op_DataFrame_for_null_check = pd.DataFrame()
                op_DataFrame_for_null_check = check_null_Agg(ip_DataFrame_for_null_check,op_DataFrame_for_null_check)
                op_DataFrame_for_null_check_summary=op_DataFrame_for_null_check[op_DataFrame_for_null_check['Null_agg']>0]
                if (op_DataFrame_for_null_check_summary.empty == True):
                    #st.write('No Nulls found in the DataFrame')
                    st.success('No Nulls found in the DataFrame', icon="✅")
                else:
                    st.write(op_DataFrame_for_null_check_summary)
            
            # Duplicate Checks for Input Data Frame
            # -------------------------------------
            with st.expander("Duplicate Checks"):
                ip_DataFrame_for_dup_check = st.session_state.df_promotions_subselect
                if ip_DataFrame_for_dup_check.empty == False :
                    op_DataFrame_for_dup_check = pd.DataFrame()
                    KeyField = ['PromotionID','ProductID','LocationID','ActiveFrom','ActiveUpTo']
                    op_DataFrame_for_dup_check = row_find_duplicates(ip_DataFrame_for_dup_check,op_DataFrame_for_dup_check,KeyField)
                    op_DataFrame_for_dup_check_summary = op_DataFrame_for_dup_check[(op_DataFrame_for_dup_check['KeyField_is_Dup']>0) | (op_DataFrame_for_dup_check['Row_is_Dup']>0)]
                    
                    if (op_DataFrame_for_dup_check_summary.empty == True):
                        #st.write('No Duplicates found in the DataFrame')
                        st.success('No Duplicates found in the DataFrame', icon="✅")
                    else:
                        st.write(op_DataFrame_for_dup_check_summary)
                        st.write('Duplicate Exception Records:',op_DataFrame_for_dup_check_summary.shape[0],'Duplicate Exception Columns :',op_DataFrame_for_dup_check_summary.shape[1]-st.session_state.df_promotions_info.shape[1])
            
            # Set Relations between Input Data Frames
            # ---------------------------------------
            # Set Relations between Promotions and Products
            if (st.session_state.df_prod_subselect.empty == False) & (st.session_state.df_promotions_subselect.empty == False):
                with st.expander("Promotions[ProductID] vs Promotion File"):
                    prod_set_diff_df = pd.DataFrame()
                    df1_set_check_name = 'Products'
                    df1_set_check = st.session_state.df_prod_subselect
                    df2_set_check_name = 'Promotions'
                    df2_set_check = st.session_state.df_promotions_subselect
                    Column_name = "ProductID"

                    Df_Differences = pd.DataFrame()
                    prod_set_diff_df = set_diff(df1_set_check_name,df1_set_check,
                                    df2_set_check_name,df2_set_check,
                                    Column_name,
                                    Df_Differences)
                    
                    st.write(prod_set_diff_df)
                
                # Set Relations between Promotions and Locations
                with st.expander("Promotions[LocationID] vs Location File"):
                    loc_set_diff_df = pd.DataFrame()
                    df1_set_check_name = 'Locations'
                    df1_set_check = st.session_state.df_loc_subselect

                    df2_set_check_name = 'Promotions'
                    df2_set_check = st.session_state.df_promotions_subselect

                    Column_name = "LocationID"

                    Df_Differences= pd.DataFrame()
                    loc_set_diff_df = set_diff(df1_set_check_name,df1_set_check,
                                    df2_set_check_name,df2_set_check,
                                    Column_name,
                                    Df_Differences)
                    st.write(loc_set_diff_df)

            # Visualizations for Input Data Frame
            # -----------------------------------   
            with st.expander("Visualizations"):
                               
            # Null Checks   
                if 'PromotionID_null' in op_DataFrame_for_null_check_summary.columns:
                    promo_null_var =  op_DataFrame_for_null_check_summary['PromotionID_null'].sum()
                else : 
                    promo_null_var = 0
                
                if 'ProductID_null' in op_DataFrame_for_null_check_summary.columns:
                    prod_null_var =  op_DataFrame_for_null_check_summary['ProductID_null'].sum()
                else : 
                    prod_null_var = 0
            
                if 'LocationID_null' in op_DataFrame_for_null_check_summary.columns:
                    loc_null_var =  op_DataFrame_for_null_check_summary['LocationID_null'].sum()
                else : 
                    loc_null_var = 0
                df_null_visual_rows = [
                                ['Unique_Promotions',st.session_state.df_promotions_info['PromotionID'].nunique()],
                                ['Unique_Products',st.session_state.df_promotions_info['ProductID'].nunique()],
                                ['Unique_Locations',st.session_state.df_promotions_info['LocationID'].nunique()],
                                ['Total_Nulls',op_DataFrame_for_null_check_summary.shape[0]],
                                ['Nulls_in_PromotionID',promo_null_var],
                                ['Nulls_in_ProductID',prod_null_var],
                                ['Nulls_in_LocationID',loc_null_var],
                                ['Nulls_in_Other_Fields',op_DataFrame_for_null_check_summary[op_DataFrame_for_null_check_summary['Null_agg']>1]['Null_agg'].count()]
                                ]
                df_null_visual = pd.DataFrame(df_null_visual_rows,columns = ['Category','count'])
                df_null_visual_fig = px.bar(df_null_visual, x="Category", y="count", color='Category',hover_data=["Category", "count"],height=400,title='Null Checks')
                st.write(df_null_visual_fig)

            # Exceptions of Input DataFrame
            # -----------------------------
            st.subheader('Extract Exceptions')
            with st.expander("Download Exceptions"):
                
                promotion_exceptions = st.session_state.df_promotions_subselect.merge(op_DataFrame_for_null_check,on=st.session_state.promotions_selected_cols).merge(op_DataFrame_for_dup_check,on=st.session_state.promotions_selected_cols )
                promotion_exceptions = promotion_exceptions.drop_duplicates()
                op_extension = 'xlsx'
                output = BytesIO()
                writer = pd.ExcelWriter(output, engine='xlsxwriter')
                promotions_data = [
                            ['PromotiontID_Total_Count',st.session_state.df_promotions_info['PromotionID'].count() ],
                            ['PromotiontID_Unique_Unique',st.session_state.df_promotions_info['PromotionID'].nunique() ],
                            ['ProductID_Total_Count',st.session_state.df_promotions_info['ProductID'].count() ],
                            ['ProductID_unique_Count',st.session_state.df_promotions_info['ProductID'].nunique() ], 
                            ['ProductName_Unique_Count', st.session_state.df_promotions_info['ProductName'].nunique()], 
                            
                            ['LocationID_Unique_Count', st.session_state.df_promotions_info['LocationID'].nunique()], 
                            ['LocationName_Unique_Count', st.session_state.df_promotions_info['LocationName'].nunique()],
                            
                            ['ActiveFrom_min', st.session_state.df_promotions_info['ActiveFrom'].min()],
                            ['ActiveFrom_max',st.session_state.df_promotions_info['ActiveFrom'].max()],
                            ['ActiveUpTo_min', st.session_state.df_promotions_info['ActiveUpTo'].min()],
                            ['ActiveUpTo_max',st.session_state.df_promotions_info['ActiveUpTo'].max()],
                           
                            ['Strategy',st.session_state.df_promotions_info['Strategy'].nunique()],

                            ['# Nulls in DataFrame', op_DataFrame_for_null_check_summary.shape[0]],
                            ['# Duplicates in DataFrame', op_DataFrame_for_dup_check_summary.shape[0]],
                            ]
                promotion_summary = pd.DataFrame(promotions_data, columns=['Description', 'value'])
                promotion_summary.to_excel(writer, index=False, sheet_name='Promotions_Stats')

                if  (op_DataFrame_for_null_check_summary.empty == False):
                    op_DataFrame_for_null_check_summary.to_excel(writer, index=False, sheet_name='Nulls')
                
                if (op_DataFrame_for_dup_check_summary.empty == False):
                    op_DataFrame_for_dup_check_summary.to_excel(writer, index=False, sheet_name='Duplicates')
                
                if prod_set_diff_df.empty == False:
                    prod_set_diff_df.to_excel(writer, index=False, sheet_name='Products_Set_Differences')

                if loc_set_diff_df.empty == False:
                    loc_set_diff_df.to_excel(writer, index=False, sheet_name='Locations_Set_Differences')
                
                writer.close()
                promotion_exceptions_download = output.getvalue()

                st.download_button(
                            label="Download All Promotions Exceptions",
                            data = promotion_exceptions_download,
                            file_name= 'Promotion_Exceptions.xlsx',
                        )

# ============================================================================================================================================                                    
# Prices Tab
# ----------
with Prices:
    st.info('Pre Requisites : Products , Locations')
    if prices_file is None :  
        st.error('Prices File is not uploaded')
        
    else:
        if prices_file.type == 'text/csv' :
            Prices_init_upload = pd.read_csv(prices_file,encoding = 'latin-1', delimiter=selected_symbol)
        elif prices_file.type == 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' :
            Prices_init_upload = pd.read_excel(prices_file)
        elif prices_file.type == 'application/octet-stream':
            Prices_init_upload = pd.read_parquet(prices_file,engine = "pyarrow")
        else :
            st.write('Uploaded File not in accepted Format')

        st.subheader('Uploaded File')
        st.write(Prices_init_upload.head())
        st.write('Columns of Prices File Uploaded \n',tuple(Prices_init_upload.columns))
    
        def prices_rename_callback():
            st.session_state.df_prices = Prices_init_upload
            st.session_state.prices_rename_button = True
            st.session_state.prices_subselect_button = True

        def prices_subselect_callback():
            st.session_state.df_prices_subselect = st.session_state.df_prices
            st.session_state.prices_rename_button = True
            st.session_state.prices_subselect_button = True
        
        default_df_prices = pd.DataFrame({'ProductID':[],
                                    'ProductName': [],
                                    'LocationID':[],
                                    'LocationName' : [],
                                    'ActiveFrom':[],       
                                    'ActiveUpTo':[],       
                                    'CustomerPrice':[],
                                    'Type':[],
                                    'Currency':[],
                                    })
        
        st.write('Standardized Prices DataFrame Columns : \n',tuple(default_df_prices.columns))
        
        # Rename Input Data Frame's Fields to Default
        # -------------------------------------------
        with st.expander("Rename_Prices"):
            with st.form(key="prices_rename_form"):
                    
                st.session_state.prices_cols = st.multiselect('select columns:', Prices_init_upload.columns,default=[])
                st.session_state.prices_new_cols = st.multiselect('select rename_cols', default_df_prices.columns,default=[])
                prices_rename_button = st.form_submit_button(label='Rename',on_click = prices_rename_callback())
                
                
                if prices_rename_button or st.session_state.prices_rename_button:
                    for indx in range(len(st.session_state.prices_cols)):
                        st.write(st.session_state.prices_cols[indx]," - ",st.session_state.prices_new_cols[indx])
                        st.session_state.df_prices = st.session_state.df_prices.rename(columns={st.session_state.prices_cols[indx]: st.session_state.prices_new_cols[indx]})
                        
            st.write(st.session_state.df_prices.head())

        # Subselect desired fields from input Data Frame
        # ----------------------------------------------            
        st.session_state.df_prices_subselect = st.session_state.df_prices 
        with st.expander("Subselect_Prices"):   
            with st.form(key="prices_sub_select_form"):
                
                st.session_state.prices_selected_cols = st.multiselect('select columns:', st.session_state.df_prices_subselect.columns,default=[])
                
                prices_subselect_button = st.form_submit_button(label='Subselect',on_click = prices_subselect_callback())
                
                if prices_subselect_button or st.session_state.prices_subselect_button:
                    st.write(st.session_state.prices_selected_cols)
                    st.session_state.df_prices_subselect = st.session_state.df_prices_subselect[st.session_state.prices_selected_cols]

        # Type Casting the Input DataFrame
        # --------------------------------
        if (st.session_state.df_prices_subselect.empty == False):    
            st.session_state.df_prices_subselect = st.session_state.df_prices_subselect.astype('string')
            if ('CustomerPrice' in  st.session_state.df_prices_subselect.columns) :
                st.session_state.df_prices_subselect['CustomerPrice'] = st.session_state.df_prices_subselect['CustomerPrice'].astype('Float64')
           
            if ('ActiveFrom' in  st.session_state.df_prices_subselect.columns) :    
                st.session_state.df_prices_subselect['ActiveFrom'] = pd.to_datetime(st.session_state.df_prices_subselect['ActiveFrom'])
                st.session_state.df_prices_subselect['ActiveFrom'] = st.session_state.df_prices_subselect['ActiveFrom'].dt.strftime('%Y/%m/%d')
            
            if ('ActiveUpTo' in  st.session_state.df_prices_subselect.columns) :    
                st.session_state.df_prices_subselect['ActiveUpTo'] = pd.to_datetime(st.session_state.df_prices_subselect['ActiveUpTo'])
                st.session_state.df_prices_subselect['ActiveUpTo'] = st.session_state.df_prices_subselect['ActiveUpTo'].dt.strftime('%Y/%m/%d')
                st.info('Defaulted Active From and Active Upto date field to YYYY/MM/DD Format')
            st.write(st.session_state.df_prices_subselect.head())            

            # Statistics of Input Data Frame
            # ------------------------------
            st.session_state.df_prices_info = st.session_state.df_prices_subselect                        
            with st.expander("Prices Stats"):
                st.session_state.df_prices_info = pd.concat([st.session_state.df_prices_info,default_df_prices],axis = 0)
                st.write(st.session_state.df_prices_info.head())
                
                col1,col2,col3,col4,col5,col6 = st.columns(6)
                col1.metric(label="Prices_Dateframe_Shape", value=st.session_state.df_prices_info.shape[0],delta = st.session_state.df_prices_info.shape[1])
                col2.metric(label="ProductID_Total_Count", value=st.session_state.df_prices_info['ProductID'].count())
                col3.metric(label="ProductID_Unique_Count", value=st.session_state.df_prices_info['ProductID'].nunique())
                col4.metric(label="ProductName_Unique_Count", value=st.session_state.df_prices_info['ProductName'].nunique())
                col5.metric(label="LocationID_Unique_Count", value=st.session_state.df_prices_info['LocationID'].nunique())
                col6.metric(label="LocationName_Unique_Count", value=st.session_state.df_prices_info['LocationName'].nunique())
                
                col7,col8,col9,col10 = st.columns(4)
                col7.metric(label="ActiveFrom_min", value=st.session_state.df_prices_info['ActiveFrom'].min())
                col8.metric(label="ActiveFrom_max", value=st.session_state.df_prices_info['ActiveFrom'].max())
                col9.metric(label="ActiveUpTo_min", value=st.session_state.df_prices_info['ActiveUpTo'].min())
                col10.metric(label="ActiveUpTo_max", value=st.session_state.df_prices_info['ActiveUpTo'].max())
                
                col11,col12,col13,col14 = st.columns(4)
                col11.metric(label="Type_nunique", value=st.session_state.df_prices_info['Type'].nunique())
                col12.metric(label="Currency_nunique", value = st.session_state.df_prices_info['Currency'].nunique())
                col13.metric(label="CustomerPrice_0_Prices", value = (st.session_state.df_prices_info[st.session_state.df_prices_info['CustomerPrice']==0]['CustomerPrice'].count()))
                col14.metric(label="CustomerPrice_-ve_prices", value = (st.session_state.df_prices_info[st.session_state.df_prices_info['CustomerPrice']<0]['CustomerPrice'].count()))

                #Calculating Total number of ProductID-LocationID combinations in Prices file
                if 'ProductID' in st.session_state.df_prices_subselect.columns and 'LocationID' in st.session_state.df_prices_subselect.columns:
                    unique_combinations = st.session_state.df_prices_subselect.groupby(
                        ['ProductID', 'LocationID']).size().reset_index(name='Count')
                    total_combinations = unique_combinations.shape[0]
                    st.write('Total number of ProductID-LocationID combinations in Prices file:', total_combinations)
                else:
                    st.info('ProductID or LocationID column missing in subselected Prices data.')


                #Calculating ProductID-LocationID combinations in Sales which are not in Prices
                if 'ProductID' in st.session_state.df_sales_subselect.columns and 'LocationID' in st.session_state.df_sales_subselect.columns and 'ProductID' in st.session_state.df_prices_subselect.columns and 'LocationID' in st.session_state.df_prices_subselect.columns:
                # Creating Combination columns in both DataFrames
                    st.session_state.df_prices_subselect["Combination"] = st.session_state.df_prices_subselect["ProductID"].astype(str) + "_" + st.session_state.df_prices_subselect['LocationID'].astype(str)
                    st.session_state.df_sales_subselect["Combination"] = st.session_state.df_sales_subselect["ProductID"].astype(str) + "_" + st.session_state.df_sales_subselect['LocationID'].astype(str)

                    not_in_prices_df = st.session_state.df_sales_subselect[~st.session_state.df_sales_subselect['Combination'].isin(st.session_state.df_prices_subselect['Combination'])]
                    unique_combinations_count = not_in_prices_df['Combination'].nunique()
                    st.write('ProductID-LocationID combinations in Sales which are not in Prices:', unique_combinations_count )
                else:
                    st.write('ProductID or LocationID column missing in subselected data.')


                #Calculating ProductID-LocationID combinations in Prices which are not in Sales
                if ('ProductID' in st.session_state.df_prices_subselect.columns and 'LocationID' in st.session_state.df_prices_subselect.columns and 'ProductID' in st.session_state.df_sales_subselect.columns and 'LocationID' in st.session_state.df_sales_subselect.columns):

                    # Finding unique combinations in Prices but not in Sales
                    not_in_sales_df = st.session_state.df_prices_subselect[~st.session_state.df_prices_subselect['Combination'].isin(st.session_state.df_sales_subselect['Combination'])]
                    # Counting unique combinations
                    unique_combinations_count = not_in_sales_df['Combination'].nunique()
                    st.write('ProductID-LocationID combinations in Prices which are not in Sales:',unique_combinations_count)
                else:
                    st.write('ProductID or LocationID column missing in subselected data.')
                
            # Exceptions of Input DataFrame
            # -----------------------------
            st.subheader('Exceptions')
            # Null Checks for Input Data Frame
            # --------------------------------
            with st.expander("Null Checks"): 
                ip_DataFrame_for_null_check = st.session_state.df_prices_subselect
                op_DataFrame_for_null_check = pd.DataFrame()
                op_DataFrame_for_null_check = check_null_Agg(ip_DataFrame_for_null_check,op_DataFrame_for_null_check)
                op_DataFrame_for_null_check_summary=op_DataFrame_for_null_check[op_DataFrame_for_null_check['Null_agg']>0]
                if (op_DataFrame_for_null_check_summary.empty == True):
                    #st.write('No Nulls found in the DataFrame')
                    st.success('No Nulls found in the DataFrame', icon="✅")
                else:
                    st.write(op_DataFrame_for_null_check_summary)
            
            # Duplicate Checks for Input Data Frame
            # -------------------------------------
            with st.expander("Duplicate Checks"):
                ip_DataFrame_for_dup_check = st.session_state.df_prices_subselect
                if ip_DataFrame_for_dup_check.empty == False :
                    op_DataFrame_for_dup_check = pd.DataFrame()
                    KeyField = ['ProductID','LocationID','Type','ActiveFrom','ActiveUpTo']
                    op_DataFrame_for_dup_check = row_find_duplicates(ip_DataFrame_for_dup_check,op_DataFrame_for_dup_check,KeyField)
                    op_DataFrame_for_dup_check_summary = op_DataFrame_for_dup_check[(op_DataFrame_for_dup_check['KeyField_is_Dup']>0) | (op_DataFrame_for_dup_check['Row_is_Dup']>0)]
                    
                    if (op_DataFrame_for_dup_check_summary.empty == True):
                        #st.write('No Duplicates found in the DataFrame')
                        st.success('No Duplicates found in the DataFrame', icon="✅")
                    else:
                        st.write(op_DataFrame_for_dup_check_summary)
                        st.write('Duplicate Exception Records:',op_DataFrame_for_dup_check_summary.shape[0],'Duplicate Exception Columns :',op_DataFrame_for_dup_check_summary.shape[1]-st.session_state.df_prices_info.shape[1])
            
            # Price Check for input Data Frame
            # -------------------------------
            with st.expander("Price Check"):
                df_prices_CustomerPrice_is_0 = st.session_state.df_prices_info[st.session_state.df_prices_info['CustomerPrice']== 0]
                df_prices_CustomerPrice_is_negative = st.session_state.df_prices_info[st.session_state.df_prices_info['CustomerPrice']< 0]
                
                if df_prices_CustomerPrice_is_0.empty == True:
                    #st.write('No 0 Prices')
                    st.success('No 0 Prices!', icon="✅")
                else:
                    st.write('Customer Prices with 0 Prices:', df_prices_CustomerPrice_is_0)
                
                if df_prices_CustomerPrice_is_negative.empty == True:
                    #st.write('No Negative Prices')
                    st.success('No Negative Prices!', icon="✅")
                else:
                    st.write('Customer Price with Negative Prices:',df_prices_CustomerPrice_is_negative)

            # Set Relations between Input Data Frames
            # ---------------------------------------
            # Set Relations between Prices and Prices
            if (st.session_state.df_prod_subselect.empty == False) & (st.session_state.df_prices_subselect.empty == False):
                with st.expander("Prices[ProductID] vs Product File"):
                    prod_set_diff_df = pd.DataFrame()
                    # if st.session_state.df_prod_subselect == '':
                    #     st.write('Product File isnt uploaded')
                    # else:
                    df1_set_check_name = 'Products'
                    df1_set_check = st.session_state.df_prod_subselect
                    df2_set_check_name = 'Prices'
                    df2_set_check = st.session_state.df_prices_subselect
                    Column_name = "ProductID"

                    Df_Differences = pd.DataFrame()
                    prod_set_diff_df = set_diff(df1_set_check_name,df1_set_check,
                                    df2_set_check_name,df2_set_check,
                                    Column_name,
                                    Df_Differences)
                    
                    st.write(prod_set_diff_df)
                
                # Set Relations between Prices and Locations
                with st.expander("Prices[LocationID] vs Location File"):
                    loc_set_diff_df = pd.DataFrame()
                    # if st.session_state.df_loc_subselect == '' :
                    #     st.write('Location File isnt uploaded')
                    # else:
                    df1_set_check_name = 'Locations'
                    df1_set_check = st.session_state.df_loc_subselect

                    df2_set_check_name = 'Prices'
                    df2_set_check = st.session_state.df_prices_subselect

                    Column_name = "LocationID"

                    Df_Differences= pd.DataFrame()
                    loc_set_diff_df = set_diff(df1_set_check_name,df1_set_check,
                                    df2_set_check_name,df2_set_check,
                                    Column_name,
                                    Df_Differences)
                    st.write(loc_set_diff_df)

            # Visualizations for Input Data Frame
            # -----------------------------------   
            with st.expander("Visualizations"):
                               
            # Null Checks   
                if 'ProductID_null' in op_DataFrame_for_null_check_summary.columns:
                    prod_null_var =  op_DataFrame_for_null_check_summary['ProductID_null'].sum()
                else : 
                    prod_null_var = 0
            
                if 'LocationID_null' in op_DataFrame_for_null_check_summary.columns:
                    loc_null_var =  op_DataFrame_for_null_check_summary['LocationID_null'].sum()
                else : 
                    loc_null_var = 0
                df_null_visual_rows = [
                                ['Unique_Products',st.session_state.df_prices_info['ProductID'].nunique()],
                                ['Unique_Locations',st.session_state.df_prices_info['LocationID'].nunique()],
                                ['Total_Nulls',op_DataFrame_for_null_check_summary.shape[0]],
                                ['Nulls_in_ProductID',prod_null_var],
                                ['Nulls_in_LocationID',loc_null_var],
                                
                                ['Nulls_in_Other_Fields',op_DataFrame_for_null_check_summary[op_DataFrame_for_null_check_summary['Null_agg']>1]['Null_agg'].count()]
                                ]
                df_null_visual = pd.DataFrame(df_null_visual_rows,columns = ['Category','count'])
                df_null_visual_fig = px.bar(df_null_visual, x="Category", y="count", color='Category',hover_data=["Category", "count"],height=400,title='Null Checks')
                st.write(df_null_visual_fig)

            # Exceptions of Input DataFrame
            # -----------------------------
            st.subheader('Extract Exceptions')
            with st.expander("Download Exceptions"):
                
                price_exceptions = st.session_state.df_prices_subselect.merge(op_DataFrame_for_null_check,on=st.session_state.prices_selected_cols).merge(op_DataFrame_for_dup_check,on=st.session_state.prices_selected_cols )
                price_exceptions = price_exceptions.drop_duplicates()
                op_extension = 'xlsx'
                output = BytesIO()
                writer = pd.ExcelWriter(output, engine='xlsxwriter')
                prices_data = [['ProductID_Total_Count',st.session_state.df_prices_info['ProductID'].count() ],
                            ['ProductID_unique_Count',st.session_state.df_prices_info['ProductID'].nunique() ], 
                            ['ProductName_Unique_Count', st.session_state.df_prices_info['ProductName'].nunique()], 
                            
                            ['LocationID_Unique_Count', st.session_state.df_prices_info['LocationID'].nunique()], 
                            ['LocationName_Unique_Count', st.session_state.df_prices_info['LocationName'].nunique()],
                            
                            ['ActiveFrom_min', st.session_state.df_prices_info['ActiveFrom'].min()],
                            ['ActiveFrom_max',st.session_state.df_prices_info['ActiveFrom'].max()],
                            ['ActiveUpTo_min', st.session_state.df_prices_info['ActiveUpTo'].min()],
                            ['ActiveUpTo_max',st.session_state.df_prices_info['ActiveUpTo'].max()],
                           
                            ['Type',st.session_state.df_prices_info['Type'].nunique()],

                            ['Currency',st.session_state.df_prices_info['Currency'].nunique() ],

                            ['0-CustomerPrice',st.session_state.df_prices_info[st.session_state.df_prices_info['CustomerPrice']== 0]['CustomerPrice'].count() ],
                            ['Negative-CustomerPrice',st.session_state.df_prices_info[st.session_state.df_prices_info['CustomerPrice']<0]['CustomerPrice'].count()] ,

                            ['# Nulls in DataFrame', op_DataFrame_for_null_check_summary.shape[0]],
                            ['# Duplicates in DataFrame', op_DataFrame_for_dup_check_summary.shape[0]],
                            ]
                price_summary = pd.DataFrame(prices_data, columns=['Description', 'value'])
                price_summary.to_excel(writer, index=False, sheet_name='Prices_Stats')

                if  (op_DataFrame_for_null_check_summary.empty == False):
                    op_DataFrame_for_null_check_summary.to_excel(writer, index=False, sheet_name='Nulls')
                
                if (op_DataFrame_for_dup_check_summary.empty == False):
                    op_DataFrame_for_dup_check_summary.to_excel(writer, index=False, sheet_name='Duplicates')
                
                if prod_set_diff_df.empty == False:
                    prod_set_diff_df.to_excel(writer, index=False, sheet_name='Products_Set_Differences')

                if loc_set_diff_df.empty == False:
                    loc_set_diff_df.to_excel(writer, index=False, sheet_name='Locations_Set_Differences')

                if df_prices_CustomerPrice_is_0.empty == False:
                    df_prices_CustomerPrice_is_0.to_excel(writer, index=False, sheet_name='0_Prices')

                if df_prices_CustomerPrice_is_negative.empty == False : 
                    df_prices_CustomerPrice_is_negative.to_excel(writer, index=False, sheet_name='Negavive_Prices')
                
                writer.close()
                price_exceptions_download = output.getvalue()

                st.download_button(
                            label="Download All Prices Exceptions",
                            data = price_exceptions_download,
                            file_name= 'Prices_Exceptions.xlsx',
                        )
# ============================================================================================================================================                                      