"""Check the standalone guide with network access disabled in Chromium."""
import argparse
from playwright.sync_api import sync_playwright
from catalogue import ROOT,records
from working_scad import digest


def main(**kwargs):
    items = records(ROOT,kwargs.get("filter",""))
    items = [(f,p) for f,p in items if p["assembly_details"]["steps"]]
    with sync_playwright() as driver:
        browser = driver.chromium.launch()
        for i,(folder,_) in enumerate(items):
            out = folder/"assembly"
            context = browser.new_context(offline=True,accept_downloads=True)
            page = context.new_page()
            errors = []
            page.on("pageerror",lambda error:errors.append(str(error)))
            page.goto((out/"assembly_instructions.html").as_uri())
            assert page.locator("#jump option").count()==8
            page.keyboard.press("ArrowRight")
            assert page.locator("#jump").input_value()=="page-02"
            page.locator("#jump").select_option("page-04")
            assert page.locator("#links a").count()>=2
            assert page.locator("#page").evaluate("async img=>{await img.decode();return img.naturalWidth>1000}")
            if i in (0,len(items)-1) or i%15==0:
                for file in ("assembly_instructions.pdf","parts.csv"):
                    with page.expect_download(timeout=5000) as event:
                        page.locator(f'button[title="{file}"]').click()
                    assert digest(event.value.path())==digest(out/file)
            page.set_viewport_size(dict(width=390,height=844))
            page.keyboard.press("End")
            assert page.locator("#jump").input_value()=="page-08"
            page.keyboard.press("Home")
            assert page.locator("#jump").input_value()=="page-01" and not errors,errors
            context.close()
        browser.close()
    print(len(items),"offline viewers checked")


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--filter",default="")
    main(**vars(parser.parse_args()))
