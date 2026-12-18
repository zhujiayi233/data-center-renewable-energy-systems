function write_report(out,folder)
% WRITE_REPORT  Embed only the local study's tables and figures in one file.
% The browser selects precomputed cases; all numerical work is done in MATLAB.
root=fileparts(mfilename('fullpath'));
f=fopen(fullfile(root,'templates','report_template.html'),'r','n','UTF-8'); assert(f>=0);
html=fscanf(f,'%c'); fclose(f);
m = rmfield(out,'series');
for name=["daily","n1","voltage","fault","caps","shunt"]
    m.(name)=table2struct(out.(name));
end
html=strrep(html,'@@DATA@@',jsonencode(m));
for name=["dispatch","network"]
    f=fopen(fullfile(folder,'figures',name+".png"),'rb'); assert(f>=0);
    bytes=fread(f,inf,'*uint8'); fclose(f);
    html=strrep(html,char("@@"+name+"@@"),matlab.net.base64encode(bytes));
end
f=fopen(fullfile(folder,'report.html'),'w','n','UTF-8'); assert(f>=0);
fprintf(f,'%s',html); fclose(f);
end
