<#import "template.ftl" as layout>

<@layout.logoutLayout>
  <div style="text-align:center;color:#e5e7eb">
    <h2>You have been logged out</h2>
    <a href="${url.loginUrl}">Login again</a>
  </div>
</@layout.logoutLayout>
