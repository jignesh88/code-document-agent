<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml">
<head runat="server">
    <title>User Profile CRUD</title>
</head>
<body>
    <form id="form1" runat="server">
        <h1>User Profile Management</h1>
        <div>
            <asp:Label ID="lblName" runat="server" Text="Name:"></asp:Label>
            <asp:TextBox ID="txtName" runat="server"></asp:TextBox><br />
            <asp:Label ID="lblEmail" runat="server" Text="Email:"></asp:Label>
            <asp:TextBox ID="txtEmail" runat="server"></asp:TextBox><br />
            <asp:Label ID="lblAddress" runat="server" Text="Address:"></asp:Label>
            <asp:TextBox ID="txtAddress" runat="server"></asp:TextBox><br />
        </div>
        <asp:Button ID="btnCreate" runat="server" Text="Create" /><asp:Button ID="btnRead" runat="server" Text="Read" />
        <asp:Button ID="btnUpdate" runat="server" Text="Update" /><asp:Button ID="btnDelete" runat="server" Text="Delete" />
        <br />
        <asp:GridView ID="gvUsers" runat="server" AutoGenerateColumns="true"></asp:GridView>
        <asp:Label ID="lblMessage" runat="server" Text=""></asp:Label>
    </form>
</body>
</html>